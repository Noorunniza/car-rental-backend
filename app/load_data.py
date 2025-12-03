import json
from .db import SessionLocal
from .models import Car

def load():
    session = SessionLocal()

    # Load the JSON file
    with open("car-results.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    # REAL data list is under "results"
    results = data.get("results", [])

    for item in results:

        agency = item.get("agency", {})
        pickup = item.get("pickup", {})
        car_info = item.get("car", {})
        providers = item.get("providers", [])

        # get price safely
        provider_price = None
        if providers:
            provider_price = providers[0].get("price")

        car = Car(
            provider=agency.get("name", ""),
            make=car_info.get("name", ""),          # Car name
            model=car_info.get("category", ""),     # Category used as model
            car_type=car_info.get("type", ""),
            seats=car_info.get("passengers", 0),
            transmission=car_info.get("transmission", ""),
            fuel_type=car_info.get("fuel", ""),
            price_per_day=provider_price or 0,
            currency="INR",
            location=pickup.get("address", ""),
            image=car_info.get("image", ""),
            extras={}
        )

        session.add(car)

    session.commit()
    session.close()
    print("JSON data imported successfully!")


# ⭐ ⭐ ⭐ Must add this to allow running: py -m app.load_data
if __name__ == "__main__":
    load()
