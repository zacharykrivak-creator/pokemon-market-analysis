from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base
from app.models import Card, CardSet, Price
from app.routes.prices import get_db


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    card_set = CardSet(
        id="test-set",
        name="Test Set"
    )

    card = Card(
        id="test-card",
        set_id="test-set",
        name="Test Charizard",
        number="1",
        source="sample",
        source_id="test-card"
    )

    db.add(card_set)
    db.add(card)
    db.commit()

    now = datetime.now(timezone.utc)

    # Insert observations in reverse chronological order.
    for days_ago, price in [(1, "120.00"), (3, "100.00"), (2, "110.00")]:
        db.add(Price(
            card_id="test-card",
            observed_at=now - timedelta(days=days_ago),
            source="sample",
            condition="NM",
            grading_company=None,
            grade=None,
            price_type="estimate",
            price=Decimal(price),
            currency="USD"
        ))

    db.commit()

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_history_returns_sorted_prices(client):
    response = client.get(
        "/cards/test-card/prices",
        params={
            "days": 30,
            "source": "sample",
            "price_type": "estimate"
        }
    )

    assert response.status_code == 200

    prices = response.json()

    assert len(prices) == 3

    dates = [price["observed_at"] for price in prices]
    assert dates == sorted(dates)


def test_unknown_card_returns_404(client):
    response = client.get(
        "/cards/unknown-card/prices/summary"
    )

    assert response.status_code == 404