
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models import Listing
from app.services.ebay_provider import EbayProvider
from app.services.matcher import match_listing
from app.services.price_aggregator import aggregate_daily_listing_prices


def ingest_listings(
    db: Session,
    query: str,
    target_card,
    mock_mode: bool = True,
):
    """
    Fetch eBay listings, match them, save them,
    and aggregate daily listing prices.
    """

    # STEP 1: Fetch listings
    provider = EbayProvider(mock_mode=mock_mode)
    raw_listings = provider.search_listings(query)

    saved = 0
    duplicates = 0
    matched = 0
    review = 0
    rejected = 0

    dates_to_aggregate = set()

    # STEP 2: Match listings
    for item in raw_listings:

        match = match_listing(
            title=item.get("title", ""),
            card=target_card,
            condition_raw=item.get("condition"),
        )

        status = match["match_status"]

        if status == "MATCHED":
            matched += 1
        elif status == "REVIEW":
            review += 1
        else:
            rejected += 1

        ebay_item_id = item.get("itemId")

        if not ebay_item_id:
            continue

        price_data = item.get("price", {})
        price_value = price_data.get("value")

        if price_value is None:
            continue

        item_url = item.get("itemWebUrl")

        if not item_url:
            continue

        # STEP 3: Determine snapshot date
        snapshot_date = item.get("snapshotDate")

        if not snapshot_date:
            snapshot_date = datetime.now(timezone.utc).date()
        elif isinstance(snapshot_date, str):
            snapshot_date = date.fromisoformat(snapshot_date)
        elif isinstance(snapshot_date, datetime):
            snapshot_date = snapshot_date.date()

        dates_to_aggregate.add(snapshot_date)

        # Check for existing listing
        existing = db.query(Listing).filter_by(
            ebay_item_id=ebay_item_id,
            snapshot_date=snapshot_date,
        ).first()

        if existing:
            duplicates += 1
            continue

        # Extract shipping cost
        shipping_options = item.get("shippingOptions", [])
        shipping_cost = None

        if shipping_options:
            shipping_cost = (
                shipping_options[0]
                .get("shippingCost", {})
                .get("value")
            )

        if shipping_cost in (None, ""):
            shipping_cost = None
        else:
            try:
                shipping_cost = Decimal(str(shipping_cost))
            except Exception:
                shipping_cost = None

        # Determine listing type
        buying_options = item.get("buyingOptions", [])

        listing_type = (
            "AUCTION"
            if "AUCTION" in buying_options
            else "FIXED_PRICE"
        )

        # Save listing
        listing = Listing(
            ebay_item_id=ebay_item_id,
            card_id=(
                target_card.id
                if status == "MATCHED"
                else None
            ),
            title=item.get("title", "Unknown listing"),
            price=Decimal(str(price_value)),
            currency=price_data.get("currency", "USD"),
            shipping_cost=shipping_cost,
            condition_raw=item.get("condition"),
            condition=match.get("condition"),
            grading_company=match.get("grading_company"),
            grade=match.get("grade"),
            listing_type=listing_type,
            match_status=status,
            match_reason=match.get("reason"),
            item_url=item_url,
            snapshot_date=snapshot_date,
        )

        db.add(listing)
        saved += 1

    # Commit listings before aggregation
    db.commit()

    # STEP 4: Aggregate saved listings
    price_snapshots_created = 0

    for snapshot_date in sorted(dates_to_aggregate):
        price_snapshots_created += aggregate_daily_listing_prices(
            db,
            snapshot_date=snapshot_date,
        )

    return {
        "total_retrieved": len(raw_listings),
        "saved": saved,
        "duplicates": duplicates,
        "matched": matched,
        "review": review,
        "rejected": rejected,
        "price_snapshots_created": price_snapshots_created,
    }
