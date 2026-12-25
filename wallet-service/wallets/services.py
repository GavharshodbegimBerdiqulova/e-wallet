from django.db import transaction
from rest_framework.exceptions import ValidationError

from .events import publish
from .exceptions import InsufficientFunds, WalletNotFound
from .models import Transaction, Wallet


def open_wallet(user_id, email):
    # event ikki marta kelsa ham ikkinchi hamyon ochilmaydi
    wallet, _ = Wallet.objects.get_or_create(user_id=user_id, defaults={"email": email.lower()})
    return wallet


def get_wallet(user_id):
    wallet = Wallet.objects.filter(user_id=user_id).first()
    if wallet is None:
        raise WalletNotFound()
    return wallet


@transaction.atomic
def topup(user_id, amount):
    wallet = Wallet.objects.select_for_update().filter(user_id=user_id).first()
    if wallet is None:
        raise WalletNotFound()
    wallet.balance += amount
    wallet.save()
    result = Transaction.objects.create(
        wallet=wallet, type=Transaction.Type.TOPUP, amount=amount, balance_after=wallet.balance
    )
    # event faqat tranzaksiya commit bo'lgandan keyin chiqadi
    event = {"user_id": user_id, "amount": amount}
    transaction.on_commit(lambda: publish("wallet.topup.completed", event))
    return result


def find_receiver(sender_id, email=None, number=None):
    """Email yoki hamyon raqami bo'yicha qabul qiluvchini topadi."""
    wallets = Wallet.objects.filter(number=number) if number else Wallet.objects.filter(email=email.lower())
    receiver = wallets.first()
    if receiver is None:
        raise WalletNotFound("Qabul qiluvchi topilmadi.")
    if receiver.id == sender_id:
        raise ValidationError({"detail": "O'zingizga pul o'tkazib bo'lmaydi."})
    return receiver


@transaction.atomic
def transfer(user_id, email=None, amount=0, number=None):
    sender_id = get_wallet(user_id).id
    receiver = find_receiver(sender_id, email, number)

    # ikkala hamyon doim id tartibida qulflanadi, shuning uchun deadlock bo'lmaydi
    locked = Wallet.objects.select_for_update().filter(id__in=[sender_id, receiver.id]).order_by("id")
    wallets = {wallet.id: wallet for wallet in locked}
    sender, receiver = wallets[sender_id], wallets[receiver.id]

    # balans qulflangandan keyin tekshiriladi
    if sender.balance < amount:
        raise InsufficientFunds()

    sender.balance -= amount
    receiver.balance += amount
    sender.save()
    receiver.save()

    out = Transaction.objects.create(
        wallet=sender, type=Transaction.Type.TRANSFER_OUT, amount=amount, balance_after=sender.balance
    )
    Transaction.objects.create(
        wallet=receiver,
        type=Transaction.Type.TRANSFER_IN,
        amount=amount,
        balance_after=receiver.balance,
        reference_id=out.reference_id,
    )
    event = {
        "sender_id": sender.user_id,
        "sender_email": sender.email,
        "receiver_id": receiver.user_id,
        "receiver_email": receiver.email,
        "amount": amount,
    }
    transaction.on_commit(lambda: publish("wallet.transfer.completed", event))
    return out
