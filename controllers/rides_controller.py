from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

import dtos.rides
import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dependencies import get_logged_in_user
from factories.services import ride_service_factory
from services.abc_ride_service import ABCRideService

router = APIRouter(prefix="/api/rides", tags=["rides"])

RideServ = Annotated[ABCRideService, Depends(ride_service_factory)]
CurrentUser = Annotated[models.User, Depends(get_logged_in_user)]


@router.get("/")
def get_all(_service: RideServ, current_user: CurrentUser
        ) -> list[dtos.rides.RideDto]:
    return _service.get_all_by_user(current_user.id)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create(req: dtos.rides.CreateRideReq, _service: RideServ,
        current_user: CurrentUser) -> dtos.rides.RideDto:
    try:
        return _service.create(current_user.id, req)
    except ConflictException as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    except NotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except ForbiddenException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))



@router.delete("/{ride_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(ride_id: int, _service: RideServ, current_user: CurrentUser) -> None:
    try:
        _service.delete(ride_id, current_user.id)
    except NotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except ForbiddenException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
