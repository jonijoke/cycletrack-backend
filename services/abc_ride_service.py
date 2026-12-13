import abc

import models
from dtos.rides import CreateRideReq


class ABCRideService(abc.ABC):
    @abc.abstractmethod
    def create(self, user_id: int, req: CreateRideReq) -> models.Ride:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_all_by_user(self, user_id: int) -> list[models.Ride]:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def delete(self, _id: int, user_id: int) -> None:
        raise NotImplementedError()  # pragma: no cover