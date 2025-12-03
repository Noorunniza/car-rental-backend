from pydantic import BaseModel
from typing import Optional, Any

class CarOut(BaseModel):
    id: int
    provider: Optional[str]
    make: Optional[str]
    model: Optional[str]
    car_type: Optional[str]
    seats: Optional[int]
    transmission: Optional[str]
    fuel_type: Optional[str]
    price_per_day: float
    currency: Optional[str]
    location: Optional[str]
    image: Optional[str]
    extras: Optional[Any]

    # code: Optional[str]  

    class Config:
        orm_mode = True
