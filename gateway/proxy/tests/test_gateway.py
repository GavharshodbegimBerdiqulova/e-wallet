import time
from unittest.mock import Mock, patch

import jwt
import requests
from django.conf import settings
from django.test import SimpleTestCase

WALLET = "/api/v1/wallets/my"


def make_token(token_type="access", seconds=60, key=None):
    payload = {"user_id": "7", "token_type": token_type, "exp": int(time.time()) + seconds}
    return "Bearer " + jwt.encode(payload, key or settings.JWT_SIGNING_KEY, algorithm="HS256")


@patch("proxy.views.requests.request")
class GatewayTests(SimpleTestCase):
    def service_reply(self, request):
        request.return_value = Mock(status_code=200, content=b"{}", headers={"Content-Type": "application/json"})

    def test_valid_token(self, request):
        self.service_reply(request)
        response = self.client.get(WALLET + "?page=2", HTTP_AUTHORIZATION=make_token(), HTTP_X_USER_ID="999")

        self.assertEqual(response.status_code, 200)
        method, url = request.call_args.args
        headers = request.call_args.kwargs["headers"]
        self.assertEqual(url, settings.SERVICES["wallet"] + WALLET + "?page=2")
        self.assertEqual(headers["X-User-Id"], "7")  # mijoz yuborgan 999 emas
        self.assertEqual(headers["X-Correlation-Id"], response["X-Correlation-Id"])

    def test_bad_tokens(self, request):
        bad = [
            "",
            "Bearer xato",
            make_token(seconds=-10),
            make_token(token_type="refresh"),
            make_token(key="boshqa-kalit-boshqa-kalit-boshqa-kalit"),
        ]
        for token in bad:
            response = self.client.get(WALLET, HTTP_AUTHORIZATION=token)
            self.assertEqual(response.status_code, 401, token)
        request.assert_not_called()

    def test_open_path_without_token(self, request):
        self.service_reply(request)
        response = self.client.post("/api/v1/auth/login", {}, content_type="application/json", HTTP_X_USER_ID="1")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("X-User-Id", request.call_args.kwargs["headers"])

    def test_service_down(self, request):
        request.side_effect = requests.ConnectionError
        with self.assertLogs("proxy.views", level="ERROR"):
            response = self.client.get(WALLET, HTTP_AUTHORIZATION=make_token())
        self.assertEqual(response.status_code, 502)

    def test_unknown_path(self, request):
        response = self.client.get("/api/v1/nimadir", HTTP_AUTHORIZATION=make_token())
        self.assertEqual(response.status_code, 404)

    def test_cors_allows_idempotency_key(self, request):
        response = self.client.options(
            WALLET,
            HTTP_ORIGIN="http://localhost:3000",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertIn("idempotency-key", response["Access-Control-Allow-Headers"])
