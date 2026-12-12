import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from db import Base
from dtos.bikes import CreateBikeReq
from services.bike_service import BikeService


class BikeServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.service = BikeService(self.session)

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

    def _create_bike(
        self,
        user_id: int = 1,
        name: str = "myroadbike",
        bike_type: str = "road",
    ):
        return self.service.create(
            user_id=user_id,
            req=CreateBikeReq(name=name, bike_type=bike_type),
        )

    def test_create_returns_bike_with_id_and_active_status(self):
        created = self._create_bike()

        self.assertIsNotNone(created.id)
        self.assertEqual("myroadbike", created.name)
        self.assertEqual("road", created.bike_type)
        self.assertEqual(1, created.user_id)
        self.assertTrue(created.is_active)

    def test_create_duplicate_active_name_for_same_user_raises_conflict(self):
        self._create_bike(user_id=1, name="myroadbike")

        with self.assertRaises(ConflictException) as ctx:
            self._create_bike(user_id=1, name="myroadbike")

        self.assertIn("already exists", str(ctx.exception))

    def test_create_same_name_for_different_user_succeeds(self):
        first = self._create_bike(user_id=1, name="myroadbike")
        second = self._create_bike(user_id=2, name="myroadbike")

        self.assertNotEqual(first.id, second.id)
        self.assertEqual(1, first.user_id)
        self.assertEqual(2, second.user_id)

    def test_create_same_name_after_soft_delete_succeeds(self):
        first = self._create_bike(user_id=1, name="myroadbike")
        self.service.delete(first.id, user_id=1)

        second = self._create_bike(user_id=1, name="myroadbike")

        self.assertNotEqual(first.id, second.id)
        self.assertTrue(second.is_active)

    def test_get_all_by_user_returns_empty_list_when_no_bikes(self):
        bikes = self.service.get_all_by_user(user_id=1)

        self.assertEqual([], bikes)

    def test_get_all_by_user_returns_only_users_active_bikes(self):
        active_bike = self._create_bike(user_id=1, name="myroadbike")
        archived_bike = self._create_bike(user_id=1, name="mygravel")
        self._create_bike(user_id=2, name="bikebike")
        self.service.delete(archived_bike.id, user_id=1)

        bikes = self.service.get_all_by_user(user_id=1)

        self.assertEqual(1, len(bikes))
        self.assertEqual(active_bike.id, bikes[0].id)

    def test_delete_sets_bike_inactive_without_removing_row(self):
        created = self._create_bike(user_id=1)

        self.service.delete(created.id, user_id=1)

        bike_in_db = (
            self.session.query(models.Bike).filter_by(id=created.id).first()
        )
        self.assertIsNotNone(bike_in_db)
        self.assertFalse(bike_in_db.is_active)

    def test_delete_unknown_bike_raises_not_found(self):
        with self.assertRaises(NotFoundException) as ctx:
            self.service.delete(999, user_id=1)

        self.assertIn("not found", str(ctx.exception))

    def test_delete_other_users_bike_raises_forbidden(self):
        created = self._create_bike(user_id=1)

        with self.assertRaises(ForbiddenException) as ctx:
            self.service.delete(created.id, user_id=2)

        self.assertIn("permission", str(ctx.exception))

    def test_delete_already_inactive_bike_raises_conflict(self):
        created = self._create_bike(user_id=1)
        self.service.delete(created.id, user_id=1)

        with self.assertRaises(ConflictException) as ctx:
            self.service.delete(created.id, user_id=1)

        self.assertIn("already inactive", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()