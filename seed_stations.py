from database import SessionLocal
from models import Station


def seed_stations():
    db = SessionLocal()

    try:
        stations = [
            Station(name="New Delhi", code="NDLS", city="New Delhi"),
            Station(name="Kanpur Central", code="CNB", city="Kanpur"),
            Station(name="Lucknow NR", code="LKO", city="Lucknow"),
            Station(name="Varanasi Junction", code="BSB", city="Varanasi"),
            Station(name="Agra Cantt", code="AGC", city="Agra"),
        ]

        for station in stations:
            existing_station = (
                db.query(Station)
                .filter(Station.code == station.code)
                .first()
            )

            if existing_station is None:
                db.add(station)

        db.commit()

        print("Railway stations inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_stations()