import abc

from dtos.bikes import CreateBikeReq
import models


class ABCBikeService(abc.ABC):
    @abc.abstractmethod
    def create(self, user_id: int, req: CreateBikeReq) -> models.Bike:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def get_all_by_user(self, user_id: int) -> list[models.Bike]:
        raise NotImplementedError()  # pragma: no cover

    @abc.abstractmethod
    def delete(self, _id: int, user_id: int) -> None:
        raise NotImplementedError()  # pragma: no cover