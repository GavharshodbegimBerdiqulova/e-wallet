from unittest.mock import patch

from rest_framework.test import APITestCase

from users.models import User

REGISTER = "/api/v1/auth/register"
LOGIN = "/api/v1/auth/login"
REFRESH = "/api/v1/auth/refresh"
ME = "/api/v1/users/me"
DATA = {"email": "ali@test.uz", "password": "parol12345"}


class RegisterTests(APITestCase):
    @patch("users.services.publish_user_registered")
    def test_register(self, publish):
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(REGISTER, DATA)

        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        user = User.objects.get(email="ali@test.uz")
        self.assertTrue(user.password.startswith("bcrypt"))
        publish.assert_called_once_with(user)

    @patch("users.services.publish_user_registered")
    def test_duplicate_email(self, publish):
        User.objects.create_user(**DATA)
        with self.captureOnCommitCallbacks(execute=True):
            response = self.client.post(REGISTER, {**DATA, "email": "ALI@test.uz"})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 1)
        publish.assert_not_called()

    def test_invalid_data(self):
        response = self.client.post(REGISTER, {"email": "xato", "password": "123"})
        self.assertEqual(response.status_code, 400)

    @patch("users.events.pika.BlockingConnection", side_effect=OSError)
    def test_register_works_without_rabbitmq(self, connection):
        with self.assertLogs("users.events", level="ERROR"):
            with self.captureOnCommitCallbacks(execute=True):
                response = self.client.post(REGISTER, DATA)

        self.assertEqual(response.status_code, 201)


class TokenTests(APITestCase):
    def setUp(self):
        User.objects.create_user(**DATA)

    def test_login_and_refresh(self):
        login = self.client.post(LOGIN, DATA)
        self.assertEqual(login.status_code, 200)

        refresh = self.client.post(REFRESH, {"refresh": login.data["refresh"]})
        self.assertEqual(refresh.status_code, 200)
        self.assertIn("access", refresh.data)

    def test_login_with_uppercase_email(self):
        response = self.client.post(LOGIN, {**DATA, "email": "ALI@test.uz"})
        self.assertEqual(response.status_code, 200)

    def test_wrong_password(self):
        response = self.client.post(LOGIN, {**DATA, "password": "notogri123"})
        self.assertEqual(response.status_code, 401)

    def test_bad_refresh_token(self):
        response = self.client.post(REFRESH, {"refresh": "xato"})
        self.assertEqual(response.status_code, 401)


class MeTests(APITestCase):
    def test_me(self):
        user = User.objects.create_user(**DATA)
        response = self.client.get(ME, HTTP_X_USER_ID=str(user.id))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "ali@test.uz")

    def test_me_without_header(self):
        self.assertEqual(self.client.get(ME).status_code, 401)

    def test_me_unknown_user(self):
        self.assertEqual(self.client.get(ME, HTTP_X_USER_ID="999").status_code, 404)


class ProfileTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(**DATA)

    def patch_me(self, data):
        return self.client.patch(ME, data, format="json", HTTP_X_USER_ID=str(self.user.id))

    def test_update_name_and_avatar(self):
        avatar = "data:image/png;base64,iVBORw0KGgo="
        response = self.patch_me({"first_name": "Ali", "last_name": "Valiyev", "avatar": avatar})
        self.assertEqual(response.status_code, 200)

        public = self.client.get(f"/internal/users/{self.user.id}/profile").data
        self.assertEqual(public, {"first_name": "Ali", "last_name": "Valiyev", "avatar": avatar})

    def test_bad_avatar(self):
        for avatar in ["salom", "data:image/png;base64,c2Fsb20=", "data:image/svg+xml;base64,PHN2Zz4=",
                       "data:image/png;base64," + "A" * 200000]:
            self.assertEqual(self.patch_me({"avatar": avatar}).status_code, 400, avatar[:40])
