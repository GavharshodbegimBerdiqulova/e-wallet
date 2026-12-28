from unittest.mock import Mock, patch

from django.db import IntegrityError
from django.test import TestCase

from wallets.exceptions import InsufficientFunds
from wallets.management.commands.consume_user_events import on_message
from wallets.models import Wallet
from wallets.services import open_wallet, topup, transfer


class ServiceTests(TestCase):
    def setUp(self):
        self.ali = open_wallet(1, "ali@test.uz")
        self.vali = open_wallet(2, "vali@test.uz")

    def test_open_wallet_twice(self):
        open_wallet(1, "ali@test.uz")
        self.assertEqual(Wallet.objects.count(), 2)

    def test_transfer(self):
        topup(1, 1000)
        transfer(1, "VALI@test.uz", 300)
        self.ali.refresh_from_db()
        self.vali.refresh_from_db()
        self.assertEqual((self.ali.balance, self.vali.balance), (700, 300))

    def test_not_enough_money(self):
        with self.assertRaises(InsufficientFunds):
            transfer(1, "vali@test.uz", 1)
        self.assertEqual(self.vali.transactions.count(), 0)

    def test_database_blocks_negative_balance(self):
        with self.assertRaises(IntegrityError):
            Wallet.objects.filter(user_id=1).update(balance=-1)


# testda ulanishni yopib bo'lmaydi: TestCase bitta ulanishdagi tranzaksiyada ishlaydi
@patch("wallets.management.commands.consume_user_events.close_old_connections")
class ConsumerTests(TestCase):
    def test_event_opens_wallet_once(self, close):
        channel = Mock()
        body = b'{"event_id": "1", "user_id": 5, "email": "a@test.uz"}'
        on_message(channel, Mock(), None, body)
        on_message(channel, Mock(), None, body)
        self.assertEqual(Wallet.objects.filter(user_id=5).count(), 1)
        self.assertEqual(channel.basic_ack.call_count, 2)

    def test_bad_messages_go_to_dlq(self, close):
        for body in [b"xato", b"[]", b"{}", b'{"user_id": "abc", "email": "a@test.uz"}',
                     b'{"user_id": 1e999, "email": "a@test.uz"}', b"[" * 100000]:
            channel = Mock()
            with self.assertLogs(level="ERROR"):
                on_message(channel, Mock(delivery_tag=1), None, body)
            channel.basic_nack.assert_called_once_with(delivery_tag=1, requeue=False)
            channel.basic_ack.assert_not_called()
