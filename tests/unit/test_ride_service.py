import unittest
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from db import Base
from dtos.rides import CreateRideReq
from services.ride_service import RideService


class RideServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.service = RideService(self.session)

        self._seed()

    def tearDown(self):
        self.session.close()
        self.engine.dispose()

    def _seed(self):
        self.session.add_all([
            models.User(
                id=1,
                username="matti",
                email="matti@test.com",
                hashed_password="test_pw",
            ),
            models.User(
                id=2,
                username="mikko",
                email="mikko@test.com",
                hashed_password="test_pw",
            ),
        ])
        self.session.commit()

        self.session.add_all([
            models.Bike(
                id=1,
                name="myroadbike",
                bike_type="road",
                user_id=1,
                is_active=True,
            ),
            models.Bike(
                id=2,
                name="mygravel",
                bike_type="gravel",
                user_id=1,
                is_active=False,
            ),
            models.Bike(
                id=3,
                name="bikebike",
                bike_type="road",
                user_id=2,
                is_active=True,
            ),
        ])
        self.session.commit()

    def _create_ride(
        self,
        user_id: int = 1,
        bike_id: int = 1,
        ride_date: date = date(2026, 12, 13),
        distance_km: float = 42.5,
        duration_min: int = 90,
        elevation_gain_m: int | None = 350,
        avg_power_w: int | None = 210,
    ):
        return self.service.create(
            user_id=user_id,
            req=CreateRideReq(
                ride_date=ride_date,
                distance_km=distance_km,
                duration_min=duration_min,
                elevation_gain_m=elevation_gain_m,
                avg_power_w=avg_power_w,
                bike_id=bike_id,
            ),
        )

    def test_create_returns_ride_with_id_and_fields(self):
        created = self._create_ride()

        self.assertIsNotNone(created.id)
        self.assertEqual(date(2026, 12, 13), created.ride_date)
        self.assertEqual(42.5, created.distance_km)
        self.assertEqual(90, created.duration_min)
        self.assertEqual(350, created.elevation_gain_m)
        self.assertEqual(210, created.avg_power_w)
        self.assertEqual(1, created.user_id)
        self.assertEqual(1, created.bike_id)

    def test_create_without_optional_fields_succeeds(self):
        created = self._create_ride(elevation_gain_m=None, avg_power_w=None)

        self.assertIsNotNone(created.id)
        self.assertIsNone(created.elevation_gain_m)
        self.assertIsNone(created.avg_power_w)

    def test_create_with_unknown_bike_raises_not_found(self):
        with self.assertRaises(NotFoundException) as ctx:
            self._create_ride(user_id=1, bike_id=999)

        self.assertIn("not found", str(ctx.exception))

    def test_create_with_other_users_bike_raises_forbidden(self):
        with self.assertRaises(ForbiddenException) as ctx:
            self._create_ride(user_id=1, bike_id=3)

        self.assertIn("permission", str(ctx.exception))

    def test_create_with_inactive_bike_raises_conflict(self):
        with self.assertRaises(ConflictException) as ctx:
            self._create_ride(user_id=1, bike_id=2)

        self.assertIn("inactive", str(ctx.exception))

    def test_get_all_by_user_returns_empty_list_when_no_rides(self):
        rides = self.service.get_all_by_user(user_id=1)

        self.assertEqual([], rides)

    def test_get_all_by_user_returns_only_users_rides_including_archived_bike(self):
        active_bike_ride = self._create_ride(user_id=1, bike_id=1)
        archived_bike_ride = models.Ride(
            ride_date=date(2026, 12, 10),
            distance_km=20.0,
            duration_min=50,
            user_id=1,
            bike_id=2,
        )
        self.session.add(archived_bike_ride)
        self.session.commit()
        self._create_ride(user_id=2, bike_id=3)

        rides = self.service.get_all_by_user(user_id=1)

        self.assertEqual(2, len(rides))
        self.assertEqual(
            {active_bike_ride.id, archived_bike_ride.id},
            {r.id for r in rides},
        )

    def test_delete_removes_ride_from_db(self):
        created = self._create_ride(user_id=1, bike_id=1)

        self.service.delete(created.id, user_id=1)

        ride_in_db = (
            self.session.query(models.Ride).filter_by(id=created.id).first()
        )
        self.assertIsNone(ride_in_db)

    def test_delete_unknown_ride_raises_not_found(self):
        with self.assertRaises(NotFoundException) as ctx:
            self.service.delete(999, user_id=1)

        self.assertIn("not found", str(ctx.exception))

    def test_delete_other_users_ride_raises_forbidden(self):
        created = self._create_ride(user_id=1, bike_id=1)

        with self.assertRaises(ForbiddenException) as ctx:
            self.service.delete(created.id, user_id=2)

        self.assertIn("permission", str(ctx.exception))
        ride_in_db = (
            self.session.query(models.Ride).filter_by(id=created.id).first()
        )
        self.assertIsNotNone(ride_in_db)


if __name__ == "__main__":
    unittest.main()