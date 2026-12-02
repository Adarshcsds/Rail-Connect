from sqlalchemy import select

from database import SessionLocal
from models import Station, Train


TRAIN_DATA = [
    {
        "train_number": "12004",
        "name": "Shatabdi Express",
        "source_code": "NDLS",
        "destination_code": "CNB",
    },
    {
        "train_number": "12230",
        "name": "Lucknow Mail",
        "source_code": "LKO",
        "destination_code": "NDLS",
    },
    {
        "train_number": "12555",
        "name": "Gorakhdham Express",
        "source_code": "NDLS",
        "destination_code": "LKO",
    },
]


def seed_trains():
    with SessionLocal() as db:
        try:
            for item in TRAIN_DATA:
                # Find the departure station.
                source = db.scalar(
                    select(Station).where(
                        Station.code == item["source_code"]
                    )
                )

                # Find the arrival station.
                destination = db.scalar(
                    select(Station).where(
                        Station.code == item["destination_code"]
                    )
                )

                if source is None or destination is None:
                    raise ValueError(
                        f"Station not found for train {item['train_number']}"
                    )

                # Avoid inserting the same train number twice.
                existing_train = db.scalar(
                    select(Train).where(
                        Train.train_number == item["train_number"]
                    )
                )

                if existing_train is None:
                    train = Train(
                        train_number=item["train_number"],
                        name=item["name"],
                        source_station_id=source.id,
                        destination_station_id=destination.id,
                    )

                    db.add(train)

            db.commit()
            print("Train data inserted successfully!")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    seed_trains()
    from sqlalchemy import select

from database import SessionLocal
from models import Station, Train


TRAIN_DATA = [
    {
        "train_number": "12004",
        "name": "Shatabdi Express",
        "source_code": "NDLS",
        "destination_code": "CNB",
    },
    {
        "train_number": "12230",
        "name": "Lucknow Mail",
        "source_code": "LKO",
        "destination_code": "NDLS",
    },
    {
        "train_number": "12555",
        "name": "Gorakhdham Express",
        "source_code": "NDLS",
        "destination_code": "LKO",
    },
]


def seed_trains():
    with SessionLocal() as db:
        try:
            for item in TRAIN_DATA:
                # Find the departure station.
                source = db.scalar(
                    select(Station).where(
                        Station.code == item["source_code"]
                    )
                )

                # Find the arrival station.
                destination = db.scalar(
                    select(Station).where(
                        Station.code == item["destination_code"]
                    )
                )

                if source is None or destination is None:
                    raise ValueError(
                        f"Station not found for train {item['train_number']}"
                    )

                # Avoid inserting the same train number twice.
                existing_train = db.scalar(
                    select(Train).where(
                        Train.train_number == item["train_number"]
                    )
                )

                if existing_train is None:
                    train = Train(
                        train_number=item["train_number"],
                        name=item["name"],
                        source_station_id=source.id,
                        destination_station_id=destination.id,
                    )

                    db.add(train)

            db.commit()
            print("Train data inserted successfully!")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    seed_trains()