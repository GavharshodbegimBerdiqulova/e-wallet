import secrets
import uuid

from django.db import models


def new_wallet_number():
    return "".join(secrets.choice("0123456789") for _ in range(16))


class Wallet(models.Model):
    user_id = models.BigIntegerField(unique=True)  # auth-service'dagi foydalanuvchi ID'si
    email = models.EmailField(unique=True)
    number = models.CharField(max_length=16, unique=True, default=new_wallet_number)
    balance = models.BigIntegerField(default=0)  # tiyinda
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            # baza darajasida ham balans manfiy bo'la olmaydi
            models.CheckConstraint(condition=models.Q(balance__gte=0), name="balance_not_negative"),
        ]


class Transaction(models.Model):
    class Type(models.TextChoices):
        TOPUP = "topup"
        TRANSFER_IN = "transfer_in"
        TRANSFER_OUT = "transfer_out"

    wallet = models.ForeignKey(Wallet, on_delete=models.PROTECT, related_name="transactions")
    type = models.CharField(max_length=20, choices=Type.choices)
    amount = models.BigIntegerField()
    balance_after = models.BigIntegerField()
    reference_id = models.UUIDField(default=uuid.uuid4)  # transferning ikki yozuvida bir xil
    created_at = models.DateTimeField(auto_now_add=True)


class IdempotencyRecord(models.Model):
    user_id = models.BigIntegerField()
    key = models.CharField(max_length=255)
    endpoint = models.CharField(max_length=100)
    request_hash = models.CharField(max_length=64)
    response_status = models.IntegerField()
    response_body = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user_id", "key"], name="unique_user_key"),
        ]
