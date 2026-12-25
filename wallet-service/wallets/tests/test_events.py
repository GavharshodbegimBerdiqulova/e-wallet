from unittest.mock import patch

from django.test import TestCase

from wallets.exceptions import InsufficientFunds
from wallets.services import open_wallet, topup, transfer


@patch("wallets.services.publish")
class EventTests(TestCase):
    def setUp(self):
        open_wallet(1, "ali@test.uz")
        open_wallet(2, "vali@test.uz")

    def test_events_after_commit(self, publish):
        with self.captureOnCommitCallbacks(execute=True):
            topup(1, 1000)
            transfer(1, "vali@test.uz", 400)
            publish.assert_not_called()  # commit'gacha hech narsa chiqmaydi

        types = [call.args[0] for call in publish.call_args_list]
        self.assertEqual(types, ["wallet.topup.completed", "wallet.transfer.completed"])

    def test_no_event_on_error(self, publish):
        with self.captureOnCommitCallbacks(execute=True):
            with self.assertRaises(InsufficientFunds):
                transfer(1, "vali@test.uz", 1)
        publish.assert_not_called()
