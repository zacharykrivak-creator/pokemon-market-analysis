from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.services import price_aggregator as aggregator


class Expression:
    """Minimal stand-in for SQLAlchemy column expressions."""

    def __init__(self, name="expression"):
        self.name = name

    def __eq__(self, other):
        return Expression(f"{self.name} == {other}")

    def __gt__(self, other):
        return Expression(f"{self.name} > {other}")

    def isnot(self, other):
        return Expression(f"{self.name} IS NOT {other}")


class FakeListing:
    match_status = Expression("match_status")
    card_id = Expression("card_id")
    condition = Expression("condition")
    snapshot_date = Expression("snapshot_date")
    currency = Expression("currency")
    price = Expression("price")


class FakeQuery:
    def __init__(self):
        self.filters = []

    def where(self, *conditions):
        self.filters.extend(conditions)
        return self


class FakeInsert:
    def __init__(self):
        self.rows = None
        self.conflict_constraint = None

    def values(self, rows):
        self.rows = rows
        return self

    def on_conflict_do_nothing(self, constraint):
        self.conflict_constraint = constraint
        return self


@pytest.fixture
def harness(monkeypatch):
    query = FakeQuery()
    insert_statement = FakeInsert()

    monkeypatch.setattr(aggregator, "Listing", FakeListing)
    monkeypatch.setattr(aggregator, "Price", object)
    monkeypatch.setattr(aggregator, "select", lambda model: query)
    monkeypatch.setattr(
        aggregator,
        "func",
        SimpleNamespace(
            upper=lambda expression: Expression("UPPER(currency)")
        ),
    )
    monkeypatch.setattr(aggregator, "insert", lambda model: insert_statement)

    db = MagicMock()
    db.execute.return_value.rowcount = 1

    return SimpleNamespace(
        db=db,
        query=query,
        insert_statement=insert_statement,
    )


def make_listing(
    *,
    card_id="base1-4",
    condition="NM",
    grading_company=None,
    grade=None,
    price="100.00",
):
    return SimpleNamespace(
        card_id=card_id,
        condition=condition,
        grading_company=grading_company,
        grade=grade,
        price=Decimal(price),
        currency="USD",
        match_status="MATCHED",
    )


def test_aggregates_average_median_min_max_and_count(harness):
    listings = [
        make_listing(price="150"),
        make_listing(price="175"),
        make_listing(price="200"),
        make_listing(price="225"),
        make_listing(price="250"),
    ]
    harness.db.scalars.return_value.all.return_value = listings

    inserted = aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    assert inserted == 1
    assert len(harness.insert_statement.rows) == 1

    snapshot = harness.insert_statement.rows[0]
    assert snapshot["card_id"] == "base1-4"
    assert snapshot["condition"] == "NM"
    assert snapshot["price"] == Decimal("200.00")
    assert snapshot["median_price"] == Decimal("200.00")
    assert snapshot["min_price"] == Decimal("150.00")
    assert snapshot["max_price"] == Decimal("250.00")
    assert snapshot["num_sales"] == 5
    assert snapshot["source"] == "ebay"
    assert snapshot["price_type"] == "listing"
    assert snapshot["currency"] == "USD"
    harness.db.commit.assert_called_once()


def test_separates_different_conditions_and_grades(harness):
    listings = [
        make_listing(condition="NM", price="100"),
        make_listing(condition="LP", price="80"),
        make_listing(
            condition="NM",
            grading_company="PSA",
            grade=Decimal("9"),
            price="300",
        ),
    ]
    harness.db.scalars.return_value.all.return_value = listings

    aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    rows = harness.insert_statement.rows
    assert len(rows) == 3
    assert {
        (row["condition"], row["grading_company"], row["grade"])
        for row in rows
    } == {
        ("NM", None, None),
        ("LP", None, None),
        ("NM", "PSA", Decimal("9")),
    }


def test_groups_multiple_listings_for_same_card_and_condition(harness):
    harness.db.scalars.return_value.all.return_value = [
        make_listing(price="10"),
        make_listing(price="20"),
        make_listing(price="30"),
    ]

    aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    assert len(harness.insert_statement.rows) == 1
    snapshot = harness.insert_statement.rows[0]
    assert snapshot["num_sales"] == 3
    assert snapshot["price"] == Decimal("20.00")


def test_returns_zero_without_listings(harness):
    harness.db.scalars.return_value.all.return_value = []

    inserted = aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    assert inserted == 0
    harness.db.execute.assert_not_called()
    harness.db.commit.assert_not_called()


def test_duplicate_snapshot_conflict_returns_zero(harness):
    harness.db.scalars.return_value.all.return_value = [
        make_listing(price="100")
    ]
    harness.db.execute.return_value.rowcount = 0

    inserted = aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    assert inserted == 0
    assert (
        harness.insert_statement.conflict_constraint
        == "uq_price_observation"
    )
    harness.db.commit.assert_called_once()


def test_query_filters_to_matched_listings_and_requested_date(harness):
    harness.db.scalars.return_value.all.return_value = []

    aggregator.aggregate_daily_listing_prices(
        harness.db, date(2026, 12, 24)
    )

    # Six filters: status, non-null card, non-null condition, date,
    # USD currency, and positive listing price.
    assert len(harness.query.filters) == 6
    assert any("MATCHED" in item.name for item in harness.query.filters)
    assert any("2026-12-24" in item.name for item in harness.query.filters)
