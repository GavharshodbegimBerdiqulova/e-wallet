from rest_framework.test import APITestCase

from wallets.services import open_wallet

WALLET = "/api/v1/wallets/my"
TOPUP = "/api/v1/wallets/my/topup"
TRANSFER = "/api/v1/transfers"
HISTORY = "/api/v1/wallets/my/transactions"


class ApiTests(APITestCase):
    def setUp(self):
        open_wallet(1, "ali@test.uz")
        open_wallet(2, "vali@test.uz")

    def post(self, url, data, key="k1"):
        return self.client.post(url, data, format="json", HTTP_X_USER_ID="1", HTTP_IDEMPOTENCY_KEY=key)

    def test_full_flow(self):
        self.assertEqual(self.post(TOPUP, {"amount": 1000}, "a").status_code, 201)
        response = self.post(TRANSFER, {"email": "vali@test.uz", "amount": 400}, "b")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.client.get(WALLET, HTTP_X_USER_ID="1").data["balance"], 600)

        history = self.client.get(HISTORY, HTTP_X_USER_ID="1")
        self.assertEqual(history.data["count"], 2)
        filtered = self.client.get(HISTORY + "?type=topup", HTTP_X_USER_ID="1")
        self.assertEqual(filtered.data["count"], 1)

    def test_errors(self):
        self.assertEqual(self.post(TRANSFER, {"email": "vali@test.uz", "amount": 1}).status_code, 422)
        self.assertEqual(self.post(TRANSFER, {"email": "yoq@test.uz", "amount": 1}).status_code, 404)
        self.assertEqual(self.post(TRANSFER, {"email": "ali@test.uz", "amount": 1}).status_code, 400)
        for amount in [0, -5, 1.5, "abc", 10**20]:
            self.assertEqual(self.post(TOPUP, {"amount": amount}).status_code, 400, amount)
        self.assertEqual(self.post(TOPUP, {"amount": 1}, key="").status_code, 400)
        self.assertEqual(self.client.get(WALLET).status_code, 401)
        self.assertEqual(self.client.get(WALLET, HTTP_X_USER_ID="99").status_code, 404)
