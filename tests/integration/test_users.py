from sqlalchemy import select

import models
from tests.integration.base import IntegrationTestCase

URL = "/api/users/"
REGISTER_URL = "/api/users/register"
LOGIN_URL = "/api/users/login"


class UsersIntegrationTests(IntegrationTestCase):
    def get_saved_users(self) -> list[models.User]:
        return list(self.session.scalars(select(models.User)))

    def test_register_saves_user_to_database(self):
        response = self.client.post(
            REGISTER_URL,
            json={
                "username": "matti",
                "email": "matti@test.com",
                "password": "salasana123",
            },
        )

        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertNotIn("hashed_password", body)
        self.assertNotIn("password", body)

        saved = self.get_saved_users()
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0].id, body["id"])
        self.assertEqual(saved[0].username, "matti")
        self.assertEqual(saved[0].email, "matti@test.com")
        self.assertNotEqual(saved[0].hashed_password, "salasana123")
        self.assertTrue(saved[0].hashed_password.startswith("$argon2"))

    def test_register_duplicate_returns_409_and_saves_only_once(self):
        payload = {
            "username": "matti",
            "email": "matti@test.com",
            "password": "salasana123",
        }
        self.client.post(REGISTER_URL, json=payload)

        response = self.client.post(REGISTER_URL, json=payload)

        self.assertEqual(response.status_code, 409)
        self.assertEqual(len(self.get_saved_users()), 1)

    def test_register_invalid_payload_returns_422_and_saves_nothing(self):
        cases = {
            "empty-body": {},
            "too-short-username": {
                "username": "a",
                "email": "a@test.com",
                "password": "salasana123",
            },
            "invalid-email": {
                "username": "matti",
                "email": "no-email",
                "password": "salasana123",
            },
            "too-short-password": {
                "username": "matti",
                "email": "matti@test.com",
                "password": "short",
            },
        }
        for case, payload in cases.items():
            with self.subTest(case=case):
                response = self.client.post(REGISTER_URL, json=payload)

                self.assertEqual(response.status_code, 422)
                self.assertEqual(self.get_saved_users(), [])

    def test_get_all_and_get_by_id(self):
        created = self.client.post(
            REGISTER_URL,
            json={
                "username": "mikko",
                "email": "mikko@test.com",
                "password": "salasana123",
            },
        ).json()

        all_users = self.client.get(URL)
        self.assertEqual(all_users.status_code, 200)
        self.assertEqual(len(all_users.json()), 1)

        one_user = self.client.get(f"{URL}{created['id']}")
        self.assertEqual(one_user.status_code, 200)
        self.assertEqual(one_user.json()["username"], "mikko")

        missing_user = self.client.get(f"{URL}999")
        self.assertEqual(missing_user.status_code, 404)

    def test_update_modifies_user_in_database(self):
        created = self.client.post(
            REGISTER_URL,
            json={
                "username": "matti",
                "email": "matti@test.com",
                "password": "salasana123",
            },
        ).json()

        response = self.client.patch(
            f"{URL}{created['id']}", json={"username": "matti_new"}
        )

        self.assertEqual(response.status_code, 200)
        self.session.expire_all()
        saved = self.get_saved_users()
        self.assertEqual(saved[0].username, "matti_new")

    def test_delete_removes_user_from_database(self):
        created = self.client.post(
            REGISTER_URL,
            json={
                "username": "matti",
                "email": "matti@test.com",
                "password": "salasana123",
            },
        ).json()

        response = self.client.delete(f"{URL}{created['id']}")

        self.assertEqual(response.status_code, 204)
        self.session.expire_all()
        self.assertEqual(self.get_saved_users(), [])

    def test_login_valid_credentials_returns_200_and_token(self):
        self.client.post(
            REGISTER_URL,
            json={
                "username": "matti",
                "email": "matti@test.com",
                "password": "salasana123",
            },
        )

        response = self.client.post(
            LOGIN_URL,
            json={"username": "matti", "password": "salasana123"},
        )

        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("token", body)
        self.assertEqual(len(body["token"].split(".")), 3)

    def test_login_wrong_password_returns_401(self):
        self.client.post(
            REGISTER_URL,
            json={
                "username": "matti",
                "email": "matti@test.com",
                "password": "salasana123",
            },
        )

        response = self.client.post(
            LOGIN_URL,
            json={"username": "matti", "password": "wrong_pw"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.json()["detail"], "username or password incorrect"
        )

    def test_login_unknown_user_returns_401(self):
        response = self.client.post(
            LOGIN_URL,
            json={"username": "no-name", "password": "salasana123"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.json()["detail"], "username or password incorrect"
        )