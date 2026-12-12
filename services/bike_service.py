from sqlalchemy.orm import Session

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dtos.bikes import CreateBikeReq
from services.abc_bike_service import ABCBikeService


class BikeService(ABCBikeService):
    def __init__(self, _repository: Session):
        self._repository = _repository

    def create(self, user_id: int, req: CreateBikeReq) -> models.Bike:
        existing_bike = (
            self._repository.query(models.Bike)
            .filter_by(user_id=user_id, name=req.name, is_active=True)
            .first()
        )
        if existing_bike is not None:
            raise ConflictException(f"bike with name {req.name} already exists")

        bike = models.Bike(
            name=req.name,
            bike_type=req.bike_type,
            user_id=user_id,
            is_active=True,
        )

        self._repository.add(bike)
        self._repository.commit()
        return bike

    def get_all_by_user(self, user_id: int) -> list[models.Bike]:
        return (
            self._repository.query(models.Bike)
            .filter_by(user_id=user_id, is_active=True)
            .all()
        )

    def delete(self, _id: int, user_id: int) -> None:
        bike = self._repository.query(models.Bike).filter_by(id=_id).first()
        if bike is None:
            raise NotFoundException(f"bike {_id} not found")

        if bike.user_id != user_id:
            raise ForbiddenException("you do not have permission to delete this bike")

        if not bike.is_active:
            raise ConflictException(f"bike {_id} is already inactive")

        bike.is_active = False
        self._repository.commit()