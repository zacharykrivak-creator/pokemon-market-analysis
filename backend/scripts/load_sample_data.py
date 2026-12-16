
import json
from pathlib import Path
from datetime import date

from app.database import SessionLocal
from app.models import CardSet, Card


# Find the JSON file from the main project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_DIR / "data" / "sample_data" / "cards.json"


def load_sample_data():
    # Read JSON data
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    db = SessionLocal()

    inserted_sets = 0
    updated_sets = 0
    inserted_cards = 0
    updated_cards = 0

    try:
        # --------------------------------
        # INSERT OR UPDATE SETS
        # --------------------------------

        for set_data in data["sets"]:

            existing_set = db.query(CardSet).filter_by(
                id=set_data["id"]
            ).first()

            release_date = (
                date.fromisoformat(set_data["release_date"])
                if set_data.get("release_date")
                else None
            )

            if existing_set:
                # Update existing set
                existing_set.name = set_data["name"]
                existing_set.series = set_data.get("series")
                existing_set.release_date = release_date
                existing_set.total_cards = set_data.get("total_cards")
                existing_set.image_url = set_data.get("image_url")

                updated_sets += 1

            else:
                # Insert new set
                new_set = CardSet(
                    id=set_data["id"],
                    name=set_data["name"],
                    series=set_data.get("series"),
                    release_date=release_date,
                    total_cards=set_data.get("total_cards"),
                    image_url=set_data.get("image_url")
                )

                db.add(new_set)
                inserted_sets += 1

        # Make sure sets exist before inserting cards
        db.flush()

        # --------------------------------
        # INSERT OR UPDATE CARDS
        # --------------------------------

        for card_data in data["cards"]:

            existing_card = db.query(Card).filter_by(
                source=card_data["source"],
                source_id=card_data["source_id"]
            ).first()

            if existing_card:
                # Update existing card
                existing_card.id = card_data["id"]
                existing_card.set_id = card_data["set_id"]
                existing_card.name = card_data["name"]
                existing_card.number = card_data["number"]
                existing_card.rarity = card_data.get("rarity")
                existing_card.image_url = card_data.get("image_url")

                updated_cards += 1

            else:
                # Insert new card
                new_card = Card(
                    id=card_data["id"],
                    set_id=card_data["set_id"],
                    name=card_data["name"],
                    number=card_data["number"],
                    rarity=card_data.get("rarity"),
                    image_url=card_data.get("image_url"),
                    source=card_data["source"],
                    source_id=card_data["source_id"]
                )

                db.add(new_card)
                inserted_cards += 1

        db.commit()

        print("Sample data loaded successfully!")
        print(f"Sets inserted: {inserted_sets}")
        print(f"Sets updated: {updated_sets}")
        print(f"Cards inserted: {inserted_cards}")
        print(f"Cards updated: {updated_cards}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    load_sample_data()
