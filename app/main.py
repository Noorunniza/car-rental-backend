# app/main.py
from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import json
import os

from .db import SessionLocal, engine, Base
from .models import Car
from .schemas import CarOut

app = FastAPI(title="Car Rental API")

# ⭐ Create tables if missing
Base.metadata.create_all(bind=engine)

# ⭐ Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ⭐ AUTO LOAD DATA FROM JSON (runs only when DB is empty)
def load_initial_data():
    db = SessionLocal()

    # If data already exists, skip
    if db.query(Car).first():
        db.close()
        return

    json_path = os.path.join(os.path.dirname(__file__), "..", "car-results.json")

    if not os.path.exists(json_path):
        print("❌ car-results.json not found")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        cars = json.load(f)

    for item in cars:
        car = Car(
            make=item.get("make"),
            model=item.get("model"),
            price_per_day=item.get("price_per_day"),
            car_type=item.get("car_type"),
            location=item.get("location")
        )
        db.add(car)

    db.commit()
    db.close()
    print("✅ Initial car data loaded.")

load_initial_data()



@app.get("/")
def home():
    return {"message": "Car Rental API is running"}


# SEARCH API
@app.get("/search", response_model=list[CarOut])
def search_cars(
    q: str = None,
    car_type: str = None,
    price_min: float = None,
    price_max: float = None,
    page: int = 1,
    per_page: int = 10,
    db: Session = Depends(get_db)
):
    query = db.query(Car)

    if q:
        q_like = f"%{q}%"
        query = query.filter(
            (Car.make.ilike(q_like)) |
            (Car.model.ilike(q_like)) |
            (Car.location.ilike(q_like))
        )

    if car_type:
        query = query.filter(Car.car_type == car_type)

    if price_min:
        query = query.filter(Car.price_per_day >= price_min)

    if price_max:
        query = query.filter(Car.price_per_day <= price_max)

    offset = (page - 1) * per_page
    cars = query.offset(offset).limit(per_page).all()

    return cars


@app.get("/car/{car_id}", response_model=CarOut)
def get_car(car_id: int, db: Session = Depends(get_db)):
    car = db.query(Car).filter(Car.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return car


@app.get("/locations")
def get_locations(
    q: Optional[str] = Query(None, min_length=1),
    limit: int = 10,
    db: Session = Depends(get_db),
):
    if not q:
        return []

    q_like = f"%{q}%"
    sql = text("""
        SELECT DISTINCT location
        FROM cars
        WHERE location ILIKE :q
        ORDER BY location
        LIMIT :limit
    """)

    rows = db.execute(sql, {"q": q_like, "limit": limit}).fetchall()

    results = []
    for r in rows:
        loc = r[0]
        lowered = loc.lower()

        if (" airport" in lowered or lowered.endswith("airport")):
            icon = "airport"
        elif (" city" in lowered or lowered.endswith("city") or " downtown" in lowered):
            icon = "city"
        else:
            icon = "default"

        parts = loc.split(",")
        title = parts[0].strip()
        subtitle = loc.strip()
        code = title[:3].upper()

        results.append({
            "title": title,
            "subtitle": subtitle,
            "code": code,
            "icon": icon,
        })

    return results
