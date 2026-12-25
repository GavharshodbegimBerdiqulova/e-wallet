from django.db import transaction

from .models import Notification, ProcessedEvent


def format_amount(tiyin):
    som, tiyin = divmod(tiyin, 100)
    text = f"{som:,}".replace(",", " ")
    if tiyin:
        text += f",{tiyin:02d}"
    return f"{text} so'm"


def build_notifications(event):
    """Eventdan bildirishnomalar ro'yxatini tayyorlaydi. Yaroqsiz event xato beradi."""
    amount = int(event["amount"])
    if amount <= 0:
        raise ValueError("summa noto'g'ri")
    money = format_amount(amount)

    if event["event_type"] == "wallet.topup.completed":
        items = [(event["user_id"], "Hamyon to'ldirildi", f"Hamyoningiz {money}ga to'ldirildi")]
    elif event["event_type"] == "wallet.transfer.completed":
        items = [
            (event["receiver_id"], "Pul keldi", f"Sizga {money} o'tkazildi ({event['sender_email']})"),
            (event["sender_id"], "Pul o'tkazildi", f"{event['receiver_email']} ga {money} o'tkazdingiz"),
        ]
    else:
        raise ValueError("noma'lum event turi")

    return [
        Notification(user_id=int(user_id), title=title, message=message, payload=event)
        for user_id, title, message in items
    ]


@transaction.atomic
def handle_event(event):
    event_id = event["event_id"]
    if not isinstance(event_id, str) or not event_id:
        raise ValueError("event_id yo'q")
    notifications = build_notifications(event)

    # bu event avval qayta ishlangan bo'lsa, hech narsa qilinmaydi
    _, created = ProcessedEvent.objects.get_or_create(event_id=event_id)
    if created:
        Notification.objects.bulk_create(notifications)
