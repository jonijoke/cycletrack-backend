import unittest
from datetime import date

from fastapi.testclient import TestClient

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dependencies import get_logged_in_user
from factories.services import ride_service_factory
from main import app
from tests.fakes import FakeRideService


def make_user():
    return models.User(
        id=8,
        username="matti",
        email="matti@test.com",
        hashed_password="test-pw",
    )


def make_ride_payload(**overrides):
    payload = {
        "ride_date": "2026-12-13",
        "distance_km": 42.5,
        "duration_min": 90,
        "elevation_gain_m": 350,
        "avg_power_w": 210,
        "bike_id": 1,
    }
    payload.update(overrides)
    return payload


class RidesControllerTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        app.dependency_overrides[get_logged_in_user] = make_user

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_create_returns_201_and_ride(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post("/api/rides/", json=make_ride_payload())

        self.assertEqual(201, response.status_code)
        self.assertEqual("2026-12-13", response.json()["ride_date"])
        self.assertEqual(42.5, response.json()["distance_km"])
        self.assertEqual(90, response.json()["duration_min"])
        self.assertEqual(350, response.json()["elevation_gain_m"])
        self.assertEqual(210, response.json()["avg_power_w"])
        self.assertEqual(1, response.json()["bike_id"])

    def test_create_bike_not_found_returns_404(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            raises=NotFoundException("bike 1 not found")
        )

        response = self.client.post("/api/rides/", json=make_ride_payload())

        self.assertEqual(404, response.status_code)
        self.assertEqual("bike 1 not found", response.json()["detail"])

    def test_create_bike_forbidden_returns_403(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            raises=ForbiddenException(
                "you do not have permission to use this bike"
            )
        )

        response = self.client.post("/api/rides/", json=make_ride_payload())

        self.assertEqual(403, response.status_code)
        self.assertEqual(
            "you do not have permission to use this bike",
            response.json()["detail"],
        )

    def test_create_inactive_bike_returns_409(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            raises=ConflictException("bike 1 is inactive")
        )

        response = self.client.post("/api/rides/", json=make_ride_payload())

        self.assertEqual(409, response.status_code)
        self.assertEqual("bike 1 is inactive", response.json()["detail"])

    def test_create_invalid_distance_returns_422(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post(
            "/api/rides/",
            json=make_ride_payload(distance_km=0),
        )

        self.assertEqual(422, response.status_code)

    def test_create_invalid_duration_returns_422(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post(
            "/api/rides/",
            json=make_ride_payload(duration_min=0),
        )

        self.assertEqual(422, response.status_code)

    def test_create_negative_elevation_returns_422(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post(
            "/api/rides/",
            json=make_ride_payload(elevation_gain_m=-1),
        )

        self.assertEqual(422, response.status_code)

    def test_create_invalid_avg_power_returns_422(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post(
            "/api/rides/",
            json=make_ride_payload(avg_power_w=0),
        )

        self.assertEqual(422, response.status_code)

    def test_get_all_returns_200_and_rides(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            rides=[
                models.Ride(
                    id=1,
                    ride_date=date(2026, 12, 13),
                    distance_km=42.5,
                    duration_min=90,
                    elevation_gain_m=350,
                    avg_power_w=210,
                    user_id=8,
                    bike_id=1,
                )
            ]
        )

        response = self.client.get("/api/rides/")

        self.assertEqual(200, response.status_code)
        self.assertEqual(1, len(response.json()))
        self.assertEqual("2026-12-13", response.json()[0]["ride_date"])
        self.assertEqual(42.5, response.json()[0]["distance_km"])

    def test_delete_returns_204(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.delete("/api/rides/1")

        self.assertEqual(204, response.status_code)

    def test_delete_not_found_returns_404(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            raises=NotFoundException("ride 42 not found")
        )

        response = self.client.delete("/api/rides/42")

        self.assertEqual(404, response.status_code)

    def test_delete_forbidden_returns_403(self):
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService(
            raises=ForbiddenException(
                "you do not have permission to delete this ride"
            )
        )

        response = self.client.delete("/api/rides/1")

        self.assertEqual(403, response.status_code)

    def test_create_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.post("/api/rides/", json=make_ride_payload())

        self.assertEqual(401, response.status_code)

    def test_get_all_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.get("/api/rides/")

        self.assertEqual(401, response.status_code)

    def test_delete_without_token_returns_401(self):
        del app.dependency_overrides[get_logged_in_user]
        app.dependency_overrides[ride_service_factory] = lambda: FakeRideService()

        response = self.client.delete("/api/rides/1")

        self.assertEqual(401, response.status_code)


if __name__ == "__main__":
    unittest.main()