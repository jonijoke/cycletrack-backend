from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class RideDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ride_date: date
    distance_km: float
    duration_min: int
    elevation_gain_m: int | None
    avg_power_w: int | None
    bike_id: int | None

class CreateRideReq(BaseModel):

    ride_date: date
    distance_km: float = Field(gt=0)
    duration_min: int = Field(gt=0)
    elevation_gain_m: int | None = Field(default=None, ge=0)
    avg_power_w: int | None = Field(default=None, gt=0)
    bike_id: int