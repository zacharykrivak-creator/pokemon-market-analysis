
from datetime import date, datetime, time, timezone
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models.listing import Listing
from app.models.price import Price


def aggregate_daily_listing_prices(
    db: Session,
    snapshot_date: date | None = None,
) -> int:
    """
    Aggregate matched eBay listings into daily price snapshots.

    Returns:
        Number of new price snapshots inserted.
    """

    if snapshot_date is None:
        snapshot_date = datetime.now(timezone.utc).date()

    # Retrieve matched listings for the requested date.
    # Only USD listings are included to avoid mixing currencies.

    statement = select(Listing).where(
        Listing.match_status == "MATCHED",
        Listing.card_id.isnot(None),
        Listing.condition.isnot(None),
        Listing.snapshot_date == snapshot_date,
        func.upper(Listing.currency) == "USD",
        Listing.price > 0,
    )

    listings = db.scalars(statement).all()

    if not listings:
        return 0

    # Group listings by card, condition, grading company, and grade.

    groups = {}

    for listing in listings:

        key = (
            listing.card_id,
            listing.condition,
            listing.grading_company,
            listing.grade,
        )

        if key not in groups:
            groups[key] = []

        groups[key].append(Decimal(str(listing.price)))

    # Use midnight UTC as the daily observation timestamp.

    observed_at = datetime.combine(
        snapshot_date,
        time.min,
        tzinfo=timezone.utc,
    )

    # Prepare aggregated price snapshots.

    snapshots = []

    for key, prices in groups.items():

        card_id, condition, grading_company, grade = key

        average_price = sum(prices) / len(prices)
        median_price = Decimal(str(median(prices)))

        def money(value):
            return value.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP,
            )

        snapshots.append({
            "card_id": card_id,
            "observed_at": observed_at,
            "source": "ebay",
            "condition": condition,
            "grading_company": grading_company,
            "grade": grade,
            "price_type": "listing",
            "price": money(average_price),
            "currency": "USD",
            "num_sales": len(prices),
            "median_price": money(median_price),
            "min_price": money(min(prices)),
            "max_price": money(max(prices)),
        })

    # Insert snapshots while preventing duplicate daily records.
    # PostgreSQL uses the existing unique constraint.

    statement = (
        insert(Price)
        .values(snapshots)
        .on_conflict_do_nothing(
            constraint="uq_price_observation"
        )
    )

    result = db.execute(statement)
    db.commit()

    return result.rowcount
