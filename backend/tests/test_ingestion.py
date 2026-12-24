import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.database import SessionLocal
from app.models import Card, Listing
from app.services.ingestion import ingest_listings

def test_ingestion():
    db = SessionLocal()

    try:
        # Find Base Set Charizard in PostgreSQL.
        card = db.query(Card).filter_by(id="base1-4").first()

        if card is None:
            print("Base Set Charizard not found in database.")
            return

        # Run ingestion using mock eBay data.
        results = ingest_listings(
            db=db,
            query="Charizard",
            target_card=card,
            mock_mode=True,
        )

        print("\nINGESTION RESULTS")
        print("-----------------")

        for key, value in results.items():
            print(f"{key}: {value}")

        # Verify saved listings.
        saved_listings = (
            db.query(Listing)
            .filter_by(card_id=card.id)
            .all()
        )

        print(f"\nListings linked to {card.name}: {len(saved_listings)}")

        for listing in saved_listings[:10]:
            print(
                listing.title,
                listing.price,
                listing.match_status
            )

    finally:
        db.close()


if __name__ == "__main__":
    test_ingestion()
