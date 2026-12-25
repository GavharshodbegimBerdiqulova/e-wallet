from unittest.mock import patch

import requests
from rest_framework.test import APITestCase

from wallets.services import open_wallet, topup

LOOKUP = "/api/v1/wallets/lookup"
TRANSFER = "/api/v1/transfers"
PROFILE = {"first_name": "Vali", "last_name": "Aliyev", "avatar": ""}


class LookupTests(APITestCase):
    def setUp(self):
        self.ali = open_wallet(1, "ali@test.uz")
        self.vali = open_wallet(2, "vali@test.uz")

    def lookup(self, query):
        return self.client.get(LOOKUP + query, HTTP_X_USER_ID="1")

    @patch("wallets.profiles.requests.get")
    def test_by_email_and_number(self, get):
        get.return_value.json.return_value = PROFILE
        for query in ["?email=VALI@test.uz", "?number=" + self.vali.number]:
            self.assertEqual(self.lookup(query).data, {"number": self.vali.number, **PROFILE})

    def test_errors(self):
        for query, status in [("?email=yoq@test.uz", 404), ("?number=" + self.ali.number, 400),
                              ("?number=123", 400), ("", 400)]:
            self.assertEqual(self.lookup(query).status_code, status, query)

    @patch("wallets.profiles.requests.get", side_effect=requests.ConnectionError)
    def test_auth_is_down(self, get):
        with self.assertLogs("wallets.profiles", level="ERROR"):
            response = self.lookup("?email=vali@test.uz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["first_name"], "")

    def test_transfer_by_number(self):
        topup(1, 1000)
        response = self.client.post(TRANSFER, {"number": self.vali.number, "amount": 400}, format="json",
                                    HTTP_X_USER_ID="1", HTTP_IDEMPOTENCY_KEY="n1")
        self.assertEqual(response.status_code, 201)
        self.vali.refresh_from_db()
        self.assertEqual(self.vali.balance, 400)
