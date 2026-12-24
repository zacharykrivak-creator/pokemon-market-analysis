
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Card, Price
from app.schemas import PriceResponse, PriceSummaryResponse
from app.services.analytics import calculate_price_summary


router = APIRouter(tags=["Prices"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def build_price_query(
    db: Session,
    card_id: str,
    condition: str | None = None,
    grading_company: str | None = None,
    grade: Decimal | None = None,
    source: str | None = None,
    days: int | None = None,
    price_type: str | None = None,
):
    query = db.query(Price).filter(
        Price.card_id == card_id
    )

    if condition is not None:
        query = query.filter(Price.condition == condition)

    if grading_company is not None:
        query = query.filter(
            Price.grading_company == grading_company
        )

    if grade is not None:
        query = query.filter(Price.grade == grade)

    if source is not None:
        query = query.filter(Price.source == source)

    if price_type is not None:
        query = query.filter(Price.price_type == price_type)

    if days is not None:
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        query = query.filter(Price.observed_at >= cutoff)

    return query


@router.get(
    "/cards/{card_id}/prices",
    response_model=list[PriceResponse]
)
def get_card_prices(
    card_id: str,
    condition: str | None = Query(default=None),
    grading_company: str | None = Query(default=None),
    grade: Decimal | None = Query(default=None),
    source: str | None = Query(default=None),
    days: int | None = Query(default=None, ge=1),
    price_type: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    card = db.query(Card).filter(Card.id == card_id).first()

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    query = build_price_query(
        db,
        card_id,
        condition,
        grading_company,
        grade,
        source,
        days,
        price_type
    )

    return query.order_by(Price.observed_at.asc()).all()


@router.get(
    "/cards/{card_id}/prices/summary",
    response_model=PriceSummaryResponse
)
def get_card_price_summary(
    card_id: str,
    days: int | None = Query(default=None, ge=1),
    condition: str | None = Query(default=None),
    grading_company: str | None = Query(default=None),
    grade: Decimal | None = Query(default=None),
    source: str | None = Query(default=None),
    price_type: str | None = Query(default=None),
    db: Session = Depends(get_db)
):
    card = db.query(Card).filter(Card.id == card_id).first()

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    query = build_price_query(
        db,
        card_id,
        condition,
        grading_company,
        grade,
        source,
        days,
        price_type
    )

    prices = query.order_by(Price.observed_at.asc()).all()

    summary = calculate_price_summary(prices)

    if summary is None:
        raise HTTPException(
            status_code=404,
            detail="No price history found for this card and filter"
        )

    return summary
