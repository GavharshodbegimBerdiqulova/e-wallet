from rest_framework.test import APITestCase

from notifications.services import handle_event

LIST = "/api/v1/notifications/my"


class ApiTests(APITestCase):
    def setUp(self):
        handle_event({"event_id": "e1", "event_type": "wallet.topup.completed", "user_id": 1, "amount": 150})

    def test_list_filter_and_read(self):
        item = self.client.get(LIST, HTTP_X_USER_ID="1").data["results"][0]
        self.assertEqual(item["message"], "Hamyoningiz 1,50 so'mga to'ldirildi")

        url = f"/api/v1/notifications/{item['id']}/read"
        self.assertEqual(self.client.post(url, HTTP_X_USER_ID="2").status_code, 404)  # birovniki
        self.assertEqual(self.client.post(url, HTTP_X_USER_ID="1").status_code, 200)

        self.assertEqual(self.client.get(LIST + "?is_read=true", HTTP_X_USER_ID="1").data["count"], 1)
        self.assertEqual(self.client.get(LIST + "?is_read=false", HTTP_X_USER_ID="1").data["count"], 0)
        self.assertEqual(self.client.get(LIST + "?is_read=xato", HTTP_X_USER_ID="1").status_code, 400)

    def test_without_user(self):
        self.assertEqual(self.client.get(LIST).status_code, 401)
