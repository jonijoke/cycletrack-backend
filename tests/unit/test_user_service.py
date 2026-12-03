import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.not_found_exception import NotFoundException
from custom_exceptions.unauthorized_exception import UnauthorizedException
from db import Base
from dtos.users import RegisterUserReq, UpdateUserReq
from services.user_service import UserService


class UserServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.session = sessionmaker(bind=self.engine)()
        self.service = UserService(self.session)

    def tearDown(self):
        self.session.close()
        self.engine.dispose()

    def _register_user(
        self,
        username: str = "matti",
        email: str = "matti@test.com",
        password: str = "salasana123",
    ):
        return self.service.register(
            RegisterUserReq(username=username, email=email, password=password)
        )

    def test_register_returns_user_with_id(self):
        created = self._register_user()

        self.assertIsNotNone(created.id)
        self.assertEqual("matti", created.username)
        self.assertEqual("matti@test.com", created.email)

    def test_register_hashes_the_password(self):
        user = self._register_user()

        self.assertNotEqual("salasana123", user.hashed_password)
        self.assertTrue(user.hashed_password.startswith("$argon2"))

    def test_register_same_username_twice_raises_conflict(self):
        self._register_user()

        with self.assertRaises(ConflictException) as ctx:
            self._register_user(email="matti12@test.com")

        self.assertIn("already taken", str(ctx.exception))

    def test_register_same_email_twice_raises_conflict(self):
        self._register_user()

        with self.assertRaises(ConflictException) as ctx:
            self._register_user(username="pekka", password="salasana1234")

        self.assertIn("already exists", str(ctx.exception))

    def test_get_user_by_username_returns_none_when_not_found(self):
        self.assertIsNone(self.service.get_user_by_username("no-username"))

    def test_get_user_by_email_returns_none_when_not_found(self):
        self.assertIsNone(self.service.get_user_by_email("no-email@test.com"))

    def test_get_all_returns_all_users(self):
        self._register_user()
        self._register_user(username="mikko", email="mikko@test.com")

        usernames = [u.username for u in self.service.get_all()]

        self.assertCountEqual(["matti", "mikko"], usernames)

    def test_get_by_id_returns_user(self):
        created = self._register_user()

        found = self.service.get_by_id(created.id)
        self.assertEqual("matti", found.username)

    def test_get_by_id_unknown_raises_not_found(self):
        with self.assertRaises(NotFoundException):
            self.service.get_by_id(999)

    def test_update_changes_user_fields(self):
        created = self._register_user()

        updated = self.service.update(
            created.id, UpdateUserReq(username="matti_new")
        )

        self.assertEqual("matti_new", updated.username)

    def test_delete_removes_user(self):
        created = self._register_user()

        self.service.delete(created.id)

        with self.assertRaises(NotFoundException):
            self.service.get_by_id(created.id)

    def test_login_with_correct_credentials_returns_token(self):
        self._register_user()

        token = self.service.login("matti", "salasana123")

        self.assertIsInstance(token, str)
        self.assertGreater(len(token), 0)

    def test_login_with_wrong_password_raises_unauthorized(self):
        self._register_user()

        with self.assertRaises(UnauthorizedException):
            self.service.login("matti", "wrong_pw")

    def test_login_with_unknown_user_raises_unauthorized(self):
        with self.assertRaises(UnauthorizedException):
            self.service.login("no-name", "salasana123")

    def test_login_error_message_is_the_same_for_both_failures(self):
        self._register_user()

        with self.assertRaises(UnauthorizedException) as wrong_password:
            self.service.login("matti", "wrong_pw")

        with self.assertRaises(UnauthorizedException) as unknown_user:
            self.service.login("no-name", "salasana123")

        self.assertEqual(str(wrong_password.exception), str(unknown_user.exception))

    def test_token_can_be_read_back(self):
        registered = self._register_user()
        token = self.service.login("matti", "salasana123")

        user = self.service.get_user_by_access_token(token)

        self.assertIsNotNone(user)
        self.assertEqual(registered.id, user.id)

    def test_tampered_token_returns_none(self):
        self._register_user()
        token = self.service.login("matti", "salasana123")

        tampered = token[:-1] + ("a" if token[-1] != "a" else "b")

        self.assertIsNone(self.service.get_user_by_access_token(tampered))


if __name__ == "__main__":
    unittest.main()
