from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from db import get_db
from services.bike_service import BikeService
from services.user_service import UserService
from services.ride_service import RideService


def user_service_factory(repository: Annotated[Session, Depends(get_db)]):
    return UserService(repository)

def bike_service_factory(repository: Annotated[Session, Depends(get_db)]):
    return BikeService(repository)

def ride_service_factory(repository: Annotated[Session, Depends(get_db)]):
    return RideService(repository)