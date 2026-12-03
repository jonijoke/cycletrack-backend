import abc

import models
from dtos.users import RegisterUserReq, UpdateUserReq


class ABCUserService(abc.ABC):
    @abc.abstractmethod
    def get_all(self) -> list[models.User]:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_by_id(self, _id: int) -> models.User:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def register(self, req: RegisterUserReq) -> models.User:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_user_by_username(self, username: str) -> models.User:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_user_by_email(self, email: str) -> models.User:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def update(self, _id: int, req: UpdateUserReq) -> models.User:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def delete(self, _id: int) -> None:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def login(self, username: str, password: str) -> str:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_user_by_access_token(self, access_token: str) -> models.User | None:
        raise NotImplementedError()  # pragma: no cover
