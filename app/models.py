from sqlalchemy import Column, Integer, String, Float, JSON
from .db import Base

class Car(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String)
    make = Column(String)
    model = Column(String)
    car_type = Column(String)
    seats = Column(Integer)
    transmission = Column(String)
    fuel_type = Column(String)
    price_per_day = Column(Float)
    currency = Column(String)
    location = Column(String)
    image = Column(String)
    extras = Column(JSON)
