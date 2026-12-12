from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

import dtos.bikes
import models
from custom_exceptions.conflict_exception import ConflictException
from custom_exceptions.forbidden_exception import ForbiddenException
from custom_exceptions.not_found_exception import NotFoundException
from dependencies import get_logged_in_user
from factories.services import bike_service_factory
from services.abc_bike_service import ABCBikeService

router = APIRouter(prefix="/api/bikes", tags=["bikes"])

BikeServ = Annotated[ABCBikeService, Depends(bike_service_factory)]
CurrentUser = Annotated[models.User, Depends(get_logged_in_user)]


@router.get("/")
def get_all(_service: BikeServ, current_user: CurrentUser
        ) -> list[dtos.bikes.BikeDto]:
    return _service.get_all_by_user(current_user.id)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create(req: dtos.bikes.CreateBikeReq, _service: BikeServ,
        current_user: CurrentUser) -> dtos.bikes.BikeDto:
    try:
        return _service.create(current_user.id, req)
    except ConflictException as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))


@router.delete("/{bike_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(bike_id: int, _service: BikeServ, current_user: CurrentUser) -> None:
    try:
        _service.delete(bike_id, current_user.id)
    except NotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    except ForbiddenException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    except ConflictException as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))