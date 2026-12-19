
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.analytics import compute_card_movers
from app.schemas import DashboardResponse


router = APIRouter(tags=["Dashboard"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(
    condition: str = Query(default="NM"),
    days: int = Query(default=30, ge=1),
    limit: int = Query(default=5, ge=1, le=50),
    db: Session = Depends(get_db)
):
    movers = compute_card_movers(
        session=db,
        price_type="estimate",
        condition=condition,
        days=days
    )

    most_valuable = sorted(
        movers,
        key=lambda card: card["current_price"],
        reverse=True
    )[:limit]

    gainers = sorted(
        [card for card in movers if card["change_pct"] > 0],
        key=lambda card: card["change_pct"],
        reverse=True
    )[:limit]

    losers = sorted(
        [card for card in movers if card["change_pct"] < 0],
        key=lambda card: card["change_pct"],
        reverse=True
    )[:limit]

    recently_updated = sorted(
        movers,
        key=lambda card: card["last_updated"],
        reverse=True
    )[:limit]

    return {
        "data_source": "sample",
        "most_valuable": most_valuable,
        "gainers": gainers,
        "losers": losers,
        "recently_updated": recently_updated
    }
