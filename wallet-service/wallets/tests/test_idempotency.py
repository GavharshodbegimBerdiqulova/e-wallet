from rest_framework.test import APITestCase

from wallets.models import Transaction, Wallet
from wallets.services import open_wallet

TOPUP = "/api/v1/wallets/my/topup"


class IdempotencyTests(APITestCase):
    def setUp(self):
        open_wallet(1, "ali@test.uz")

    def topup(self, amount, key="k1"):
        return self.client.post(
            TOPUP, {"amount": amount}, format="json", HTTP_X_USER_ID="1", HTTP_IDEMPOTENCY_KEY=key
        )

    def test_same_request_runs_once(self):
        first = self.topup(500)
        second = self.topup(500)
        self.assertEqual(second.status_code, 201)
        self.assertEqual(first.data, second.data)
        self.assertEqual(Wallet.objects.get(user_id=1).balance, 500)
        self.assertEqual(Transaction.objects.count(), 1)

    def test_same_key_other_body(self):
        self.topup(500)
        self.assertEqual(self.topup(900).status_code, 409)
        self.assertEqual(Wallet.objects.get(user_id=1).balance, 500)
