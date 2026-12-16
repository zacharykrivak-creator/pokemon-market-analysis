
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.main import app, get_db
from app.models import Card, CardSet


@pytest.fixture
def client():
    # Create a temporary in-memory SQLite database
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

    # Give the API a temporary database session
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Insert test data
    db = TestingSessionLocal()

    sets = [
        CardSet(id="base1", name="Base Set"),
        CardSet(id="xy12", name="Evolutions"),
        CardSet(id="swsh35", name="Champion's Path")
    ]

    db.add_all(sets)
    db.flush()

    cards = [
        Card(
            id="base1-4",
            set_id="base1",
            name="Charizard",
            number="4",
            rarity="Holo Rare",
            source="sample",
            source_id="base1-4"
        ),
        Card(
            id="xy12-11",
            set_id="xy12",
            name="Charizard",
            number="11",
            rarity="Holo Rare",
            source="sample",
            source_id="xy12-11"
        ),
        Card(
            id="swsh35-74",
            set_id="swsh35",
            name="Charizard VMAX",
            number="074",
            rarity="Secret Rare",
            source="sample",
            source_id="swsh35-74"
        )
    ]

    db.add_all(cards)
    db.commit()
    db.close()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_search_charizard_returns_three_cards(client):
    response = client.get("/cards?name=charizard")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 3
    assert all("charizard" in card["name"].lower() for card in data)


def test_get_card_by_id(client):
    response = client.get("/cards/base1-4")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == "base1-4"
    assert data["name"] == "Charizard"
    assert data["set_name"] == "Base Set"
