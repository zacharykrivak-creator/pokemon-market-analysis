
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.models import Card, CardSet, Price
from app.main import app
from app.routes.dashboard import get_db
from app.services.analytics import compute_card_movers


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    session = TestingSessionLocal()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def add_card(session, card_id, name):
    card = Card(
        id=card_id,
        set_id="test-set",
        name=name,
        number="1",
        source="test",
        source_id=card_id
    )

    session.add(card)
    session.flush()

    return card


def add_price(session, card_id, price, observed_at):
    record = Price(
        card_id=card_id,
        observed_at=observed_at,
        source="test",
        condition="NM",
        grading_company=None,
        grade=None,
        price_type="estimate",
        price=Decimal(str(price)),
        currency="USD"
    )

    session.add(record)
    session.flush()


def seed_test_data(session):
    session.add(
        CardSet(
            id="test-set",
            name="Test Set"
        )
    )
    session.flush()

    now = datetime.now(timezone.utc)
    old_date = now - timedelta(days=30)

    # Card 1: 50% gain
    add_card(session, "card-1", "Big Gainer")
    add_price(session, "card-1", 100, old_date)
    add_price(session, "card-1", 150, now)

    # Card 2: 20% gain
    add_card(session, "card-2", "Small Gainer")
    add_price(session, "card-2", 100, old_date)
    add_price(session, "card-2", 120, now)

    # Card 3: 20% loss
    add_card(session, "card-3", "Loser")
    add_price(session, "card-3", 100, old_date)
    add_price(session, "card-3", 80, now)

    # Card 4: Only one observation
    add_card(session, "card-4", "Insufficient History")
    add_price(session, "card-4", 75, now)

    session.commit()


def test_card_movers_calculations_and_sorting(db_session):
    seed_test_data(db_session)

    movers = compute_card_movers(
        session=db_session,
        price_type="estimate",
        condition="NM",
        days=30
    )

    # Card with only one observation must be excluded
    names = [card["name"] for card in movers]
    assert "Insufficient History" not in names

    # Verify percentage calculations
    results = {
        card["name"]: card
        for card in movers
    }

    assert results["Big Gainer"]["change_pct"] == pytest.approx(50.0)
    assert results["Small Gainer"]["change_pct"] == pytest.approx(20.0)
    assert results["Loser"]["change_pct"] == pytest.approx(-20.0)

    # Movers should be sorted highest percentage change first
    assert [
        card["name"] for card in movers
    ] == [
        "Big Gainer",
        "Small Gainer",
        "Loser"
    ]


def test_empty_dashboard_returns_four_empty_lists(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        client = TestClient(app)

        response = client.get(
            "/dashboard",
            params={
                "condition": "NM",
                "days": 30,
                "limit": 5
            }
        )

        assert response.status_code == 200

        data = response.json()

        assert data["data_source"] == "sample"
        assert data["most_valuable"] == []
        assert data["gainers"] == []
        assert data["losers"] == []
        assert data["recently_updated"] == []

    finally:
        app.dependency_overrides.pop(get_db, None)
