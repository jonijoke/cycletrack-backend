import unittest

from fastapi.testclient import TestClient

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dependencies import get_logged_in_user
from factories.services import bike_service_factory
from main import app
from tests.fakes import FakeBikeService


def make_user():
    return models.User(
        id=8,
        username="matti",
        email="matti@test.com",
        hashed_password="test-pw",
    )


class BikesControllerTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        app.dependency_overrides[get_logged_in_user] = make_user

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_create_returns_201_and_bike(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.post(
            "/api/bikes/",
            json={"name": "myroadbike", "bike_type": "road"},
        )

        self.assertEqual(201, response.status_code)
        self.assertEqual("myroadbike", response.json()["name"])
        self.assertEqual("road", response.json()["bike_type"])
        self.assertEqual(8, response.json()["user_id"])

    def test_create_duplicate_returns_409(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService(
            raises=ConflictException("bike with name myroadbike already exists")
        )

        response = self.client.post(
            "/api/bikes/",
            json={"name": "myroadbike", "bike_type": "road"},
        )
        self.assertEqual(409, response.status_code)
        self.assertEqual(
            "bike with name myroadbike already exists",
            response.json()["detail"],
        )

    def test_create_invalid_bike_type_returns_422(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.post(
            "/api/bikes/",
            json={"name": "myroadbike", "bike_type": "invalid_type"},
        )
        self.assertEqual(422, response.status_code)

    def test_create_empty_name_returns_422(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.post(
            "/api/bikes/",
            json={"name": "", "bike_type": "road"},
        )
        self.assertEqual(422, response.status_code)

    def test_get_all_returns_200_and_bikes(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService(
            bikes=[
                models.Bike(
                    id=1,
                    name="myroadbike",
                    bike_type="road",
                    user_id=7,
                    is_active=True,
                )
            ]
        )

        response = self.client.get("/api/bikes/")
        self.assertEqual(200, response.status_code)
        self.assertEqual(1, len(response.json()))
        self.assertEqual("myroadbike", response.json()[0]["name"])

    def test_delete_returns_204(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.delete("/api/bikes/1")

        self.assertEqual(204, response.status_code)

    def test_delete_not_found_returns_404(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService(
            raises=NotFoundException("bike 42 not found")
        )

        response = self.client.delete("/api/bikes/42")

        self.assertEqual(404, response.status_code)

    def test_delete_forbidden_returns_403(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService(
            raises=ForbiddenException("you do not have permission to delete this bike")
        )

        response = self.client.delete("/api/bikes/1")

        self.assertEqual(403, response.status_code)

    def test_delete_already_inactive_returns_409(self):
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService(
            raises=ConflictException("bike 1 is already inactive")
        )

        response = self.client.delete("/api/bikes/1")

        self.assertEqual(409, response.status_code)

    def test_create_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.post(
            "/api/bikes/",
            json={"name": "myroadbike", "bike_type": "road"},
        )

        self.assertEqual(401, response.status_code)

    def test_get_all_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.get("/api/bikes/")

        self.assertEqual(401, response.status_code)

    def test_delete_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[bike_service_factory] = lambda: FakeBikeService()

        response = self.client.delete("/api/bikes/1")

        self.assertEqual(401, response.status_code)


if __name__ == "__main__":
    unittest.main()