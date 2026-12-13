from sqlalchemy.orm import Session

import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dtos.rides import CreateRideReq
from services.abc_ride_service import ABCRideService


class RideService(ABCRideService):
    def __init__(self, _repository: Session):
        self._repository = _repository

    def create(self, user_id: int, req: CreateRideReq) -> models.Ride:
        bike = self._repository.query(models.Bike).filter_by(id=req.bike_id).first()
        if bike is None:
            raise NotFoundException(f"bike {req.bike_id} not found")

        if bike.user_id != user_id:
            raise ForbiddenException("you do not have permission on that bike")

        if not bike.is_active:
            raise ConflictException(f"bike {req.bike_id} is inactive")

        ride = models.Ride(
            ride_date=req.ride_date,
            distance_km=req.distance_km,
            duration_min=req.duration_min,
            elevation_gain_m=req.elevation_gain_m,
            avg_power_w=req.avg_power_w,
            user_id=user_id,
            bike_id=req.bike_id,
        )

        self._repository.add(ride)
        self._repository.commit()
        return ride

    def get_all_by_user(self, user_id: int) -> list[models.Ride]:
        return self._repository.query(models.Ride).filter_by(user_id=user_id).all()

    def delete(self, _id: int, user_id: int) -> None:
        ride = self._repository.query(models.Ride).filter_by(id=_id).first()
        if ride is None:
            raise NotFoundException(f"ride {_id} not found")

        if ride.user_id != user_id:
            raise ForbiddenException("you do not have permission to delete this ride")

        self._repository.delete(ride)
        self._repository.commit()