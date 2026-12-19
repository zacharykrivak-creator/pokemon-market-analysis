
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from app.database import SessionLocal
from app.models import Card, CardSet
from app.schemas import CardResponse, SetResponse
from app.routes.prices import router as prices_router
from app.routes.dashboard import router as dashboard_router


app = FastAPI(title="Pokémon Market Analytics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prices_router)
app.include_router(dashboard_router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/cards", response_model=list[CardResponse])
def search_cards(name: str, db: Session = Depends(get_db)):
    cards = (
        db.query(Card)
        .filter(Card.name.ilike(f"%{name}%"))
        .all()
    )

    results = []

    for card in cards:
        results.append({
            "id": card.id,
            "name": card.name,
            "set_id": card.set_id,
            "set_name": card.card_set.name,
            "number": card.number,
            "rarity": card.rarity,
            "image_url": card.image_url,
            "source": card.source,
            "source_id": card.source_id
        })

    return results


@app.get("/cards/{card_id}", response_model=CardResponse)
def get_card(card_id: str, db: Session = Depends(get_db)):
    card = db.query(Card).filter(Card.id == card_id).first()

    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    return {
        "id": card.id,
        "name": card.name,
        "set_id": card.set_id,
        "set_name": card.card_set.name,
        "number": card.number,
        "rarity": card.rarity,
        "image_url": card.image_url,
        "source": card.source,
        "source_id": card.source_id
    }


@app.get("/sets", response_model=list[SetResponse])
def get_sets(db: Session = Depends(get_db)):
    return db.query(CardSet).all()


@app.get("/sets/{set_id}/cards", response_model=list[CardResponse])
def get_set_cards(set_id: str, db: Session = Depends(get_db)):
    card_set = db.query(CardSet).filter(CardSet.id == set_id).first()

    if card_set is None:
        raise HTTPException(status_code=404, detail="Set not found")

    cards = db.query(Card).filter(Card.set_id == set_id).all()

    return [
        {
            "id": card.id,
            "name": card.name,
            "set_id": card.set_id,
            "set_name": card.card_set.name,
            "number": card.number,
            "rarity": card.rarity,
            "image_url": card.image_url,
            "source": card.source,
            "source_id": card.source_id
        }
        for card in cards
    ]
