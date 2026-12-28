import json
from unittest.mock import Mock, patch

from django.test import TestCase

from notifications.management.commands.consume_wallet_events import on_message
from notifications.models import Notification

TRANSFER = {
    "event_id": "e1",
    "event_type": "wallet.transfer.completed",
    "sender_id": 1,
    "sender_email": "ali@test.uz",
    "receiver_id": 2,
    "receiver_email": "vali@test.uz",
    "amount": 5000000,
}


# testda ulanishni yopib bo'lmaydi: TestCase bitta ulanishdagi tranzaksiyada ishlaydi
@patch("notifications.management.commands.consume_wallet_events.close_old_connections")
class ConsumerTests(TestCase):
    def test_duplicate_event(self, close):
        channel = Mock()
        body = json.dumps(TRANSFER)
        on_message(channel, Mock(), None, body)
        on_message(channel, Mock(), None, body)

        # jo'natuvchiga bitta, qabul qiluvchiga bitta; takrorida yangi yozuv yo'q
        self.assertEqual(Notification.objects.count(), 2)
        self.assertEqual(channel.basic_ack.call_count, 2)
        message = Notification.objects.get(user_id=2).message
        self.assertEqual(message, "Sizga 50 000 so'm o'tkazildi (ali@test.uz)")

    def test_bad_messages_go_to_dlq(self, close):
        bad = [b"xato", b"[]", b"{}", json.dumps({**TRANSFER, "amount": "abc"}), json.dumps({**TRANSFER, "event_type": "x"})]
        bad.append(json.dumps(TRANSFER).replace("5000000", "1e999"))  # cheksiz son
        bad.append("[" * 100000)  # juda chuqur JSON
        for body in bad:
            channel = Mock()
            with self.assertLogs(level="ERROR"):
                on_message(channel, Mock(delivery_tag=1), None, body)
            channel.basic_nack.assert_called_once_with(delivery_tag=1, requeue=False)
        self.assertEqual(Notification.objects.count(), 0)
