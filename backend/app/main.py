
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Card

app = FastAPI(title="Pokémon Market Analytics")


# Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/cards")
def search_cards(name: str, db: Session = Depends(get_db)):
    cards = (
        db.query(Card)
        .filter(Card.name.ilike(f"%{name}%"))
        .all()
    )

    return [
        {
            "printing_id": str(card.printing_id),
            "name": card.name,
            "set": card.card_set.name,
            "card_number": card.card_number,
            "rarity": card.rarity,
            "variant": card.variant,
            "api_source": card.api_source,
            "api_source_id": card.api_source_id
        }
        for card in cards
    ]
