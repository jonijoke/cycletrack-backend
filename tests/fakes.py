import models
from dtos.users import RegisterUserReq, UpdateUserReq
from services.abc_user_service import ABCUserService


class FakeUserService(ABCUserService):
    def __init__(
        self,
        users: list[models.User] | None = None,
        user: models.User | None = None,
        raises: Exception | None = None,
    ):
        self._users = users or []
        self._user = user
        self._raises = raises

    def get_all(self) -> list[models.User]:
        return self._users

    def get_by_id(self, _id: int) -> models.User:
        if self._raises:
            raise self._raises
        return self._users[0]

    def register(self, req: RegisterUserReq) -> models.User:
        if self._raises:
            raise self._raises
        return models.User(id=1, username=req.username, email=req.email,
                           hashed_password="$fake_hash123")

    def get_user_by_username(self, username: str) -> models.User | None:
        return self._users[0] if self._users else None

    def get_user_by_email(self, email: str) -> models.User | None:
        return self._users[0] if self._users else None

    def update(self, _id: int, req: UpdateUserReq) -> models.User:
        if self._raises:
            raise self._raises
        return models.User(
            id=_id,
            username=req.username or "testname",
            email=req.email or "test@test.com",
            hashed_password="$fake_hash123"
        )

    def delete(self, _id: int) -> None:
        if self._raises:
            raise self._raises


    def login(self, username: str, password: str) -> str:
        if self._raises:
            raise self._raises
        return 'fake-token'

    def get_user_by_access_token(self, access_token: str) -> models.User | None:
        return self._user