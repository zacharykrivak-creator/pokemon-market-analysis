
import json
from pathlib import Path
from datetime import date

from app.database import SessionLocal
from app.models import CardSet, Card


# Locate the JSON file in the main project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_DIR / "data" / "sample_data" / "cards.json"


def load_sample_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    db = SessionLocal()

    try:
        set_objects = {}
        inserted_sets = 0
        inserted_cards = 0

        # Insert sets first
        for set_data in data["sets"]:
            existing_set = db.query(CardSet).filter_by(
                api_source=set_data["api_source"],
                api_source_id=set_data["api_source_id"]
            ).first()

            if existing_set:
                set_object = existing_set
            else:
                set_object = CardSet(
                    name=set_data["name"],
                    series=set_data["series"],
                    release_date=date.fromisoformat(
                        set_data["release_date"]
                    ),
                    total_cards=set_data["total_cards"],
                    api_source=set_data["api_source"],
                    api_source_id=set_data["api_source_id"]
                )

                db.add(set_object)
                db.flush()
                inserted_sets += 1

            set_objects[set_data["key"]] = set_object

        # Insert individual card printings
        for card_data in data["cards"]:
            existing_card = db.query(Card).filter_by(
                api_source=card_data["api_source"],
                api_source_id=card_data["api_source_id"]
            ).first()

            if existing_card:
                continue

            card_set = set_objects[card_data["set_key"]]

            new_card = Card(
                set_id=card_set.set_id,
                name=card_data["name"],
                card_number=card_data["card_number"],
                rarity=card_data["rarity"],
                variant=card_data["variant"],
                api_source=card_data["api_source"],
                api_source_id=card_data["api_source_id"]
            )

            db.add(new_card)
            inserted_cards += 1

        db.commit()

        print("Sample data loaded successfully!")
        print(f"New sets inserted: {inserted_sets}")
        print(f"New cards inserted: {inserted_cards}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    load_sample_data()
