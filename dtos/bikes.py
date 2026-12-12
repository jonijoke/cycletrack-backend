from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

BikeType = Literal["road", "gravel", "mtb", "hybrid", "other"]


class BikeDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    bike_type: str
    user_id: int
    is_active: bool


class CreateBikeReq(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    bike_type: BikeType