import unittest

from fastapi.testclient import TestClient

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.not_found_exception import NotFoundException
from custom_exceptions.unauthorized_exception import UnauthorizedException
from factories.services import user_service_factory
from main import app
from tests.fakes import FakeUserService


class UsersControllerTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_get_all_returns_200_and_users(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService(
            users=[
                models.User(
                    id=1,
                    username="matti",
                    email="matti@test.com",
                    hashed_password="$argon2id$fake_hash",
                )
            ]
        )

        response = self.client.get("/api/users/")

        self.assertEqual(200, response.status_code)
        self.assertEqual(1, len(response.json()))
        self.assertEqual("matti", response.json()[0]["username"])
        self.assertNotIn("hashed_password", response.json()[0])

    def test_get_by_id_not_found_returns_404(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService(
            raises=NotFoundException("user 42 not found")
        )

        response = self.client.get("/api/users/42")

        self.assertEqual(404, response.status_code)

    def test_register_returns_201_and_user(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.post(
            "/api/users/register",
            json={
                "username": "mikko",
                "email": "mikko@test.com",
                "password": "salasana123",
            },
        )

        self.assertEqual(201, response.status_code)
        self.assertEqual("mikko", response.json()["username"])
        self.assertEqual("mikko@test.com", response.json()["email"])

    def test_register_does_not_leak_password_hash(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.post(
            "/api/users/register",
            json={
                "username": "mikko",
                "email": "mikko@test.com",
                "password": "salasana123",
            },
        )

        body = response.json()

        self.assertNotIn("hashed_password", body)
        self.assertNotIn("password", body)
        self.assertNotIn("argon2", response.text)

    def test_register_duplicate_returns_409(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService(
            raises=ConflictException("username is already taken")
        )

        response = self.client.post(
            "/api/users/register",
            json={
                "username": "mikko",
                "email": "mikko@test.com",
                "password": "salasana123",
            },
        )

        self.assertEqual(409, response.status_code)

    def test_register_with_too_short_password_returns_422(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.post(
            "/api/users/register",
            json={
                "username": "mikko",
                "email": "mikko@test.com",
                "password": "lyhyt",
            },
        )

        self.assertEqual(422, response.status_code)

    def test_register_invalid_payload_returns_422(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.post("/api/users/register", json={"username": ""})

        self.assertEqual(422, response.status_code)

    def test_update_returns_200(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.patch(
            "/api/users/1",
            json={"username": "mikko_new"},
        )

        self.assertEqual(200, response.status_code)
        self.assertEqual("mikko_new", response.json()["username"])

    def test_delete_returns_204(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.delete("/api/users/1")

        self.assertEqual(204, response.status_code)

    def test_login_returns_200_and_token(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService()

        response = self.client.post(
            "/api/users/login",
            json={"username": "matti", "password": "salasana123"},
        )

        self.assertEqual(200, response.status_code)
        self.assertEqual({"token": "fake-token"}, response.json())

    def test_login_unauthorized_returns_401(self):
        app.dependency_overrides[user_service_factory] = lambda: FakeUserService(
            raises=UnauthorizedException("username or password incorrect")
        )

        response = self.client.post(
            "/api/users/login",
            json={"username": "mikko", "password": "wrong_pw"},
        )

        self.assertEqual(401, response.status_code)
        self.assertEqual(
            "username or password incorrect", response.json()["detail"]
        )


if __name__ == "__main__":
    unittest.main()