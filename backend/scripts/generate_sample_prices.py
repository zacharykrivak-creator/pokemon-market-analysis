
import random
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from app.database import SessionLocal
from app.models import Card, Price


DAYS = 180
SOURCE = "sample"
PRICE_TYPE = "estimate"


def random_walk(start_price, days, daily_vol=0.02, seed=None):
    """Generate reproducible daily prices using a random walk."""
    rng = random.Random(seed)
    price = start_price
    output = []

    for i in range(days):
        price *= 1 + rng.gauss(0, daily_vol)

        # Keep generated prices positive.
        price = max(price, 0.01)

        observation_date = date.today() - timedelta(days=days - i)

        output.append((observation_date, round(price, 2)))

    return output


def get_starting_price(card):
    """Choose an illustrative starting price based on the sample card."""
    if "charizard" in card.name.lower():
        return 100.00

    if card.rarity and "holo" in card.rarity.lower():
        return 20.00

    if card.rarity and "secret" in card.rarity.lower():
        return 35.00

    return 3.00


def generate_price_series(card, condition, grading_company, grade,
                          start_price, seed):
    """Generate one series of sample estimate observations."""
    return random_walk(
        start_price=start_price,
        days=DAYS,
        daily_vol=0.02,
        seed=seed
    )


def load_sample_prices():
    db = SessionLocal()

    inserted = 0
    updated = 0

    try:
        # Only generate prices for cards in the sample dataset.
        cards = (
            db.query(Card)
            .filter(Card.source == SOURCE)
            .order_by(Card.id)
            .all()
        )

        if not cards:
            print("No sample cards found. Load your sample cards first.")
            return

        for card_index, card in enumerate(cards):
            raw_nm_price = get_starting_price(card)

            # Each card gets three separate price series:
            # raw Near Mint, raw Lightly Played, and PSA 10.
            series = [
                {
                    "condition": "NM",
                    "grading_company": None,
                    "grade": None,
                    "start_price": raw_nm_price,
                    "seed": 1000 + card_index * 10
                },
                {
                    "condition": "LP",
                    "grading_company": None,
                    "grade": None,
                    "start_price": raw_nm_price * 0.75,
                    "seed": 1001 + card_index * 10
                },
                {
                    "condition": "NM",
                    "grading_company": "PSA",
                    "grade": Decimal("10.0"),
                    "start_price": raw_nm_price * 6,
                    "seed": 1002 + card_index * 10
                }
            ]

            for price_series in series:
                observations = generate_price_series(
                    card=card,
                    condition=price_series["condition"],
                    grading_company=price_series["grading_company"],
                    grade=price_series["grade"],
                    start_price=price_series["start_price"],
                    seed=price_series["seed"]
                )

                for observation_date, amount in observations:
                    observed_at = datetime.combine(
                        observation_date,
                        time.min,
                        tzinfo=timezone.utc
                    )

                    identity = {
                        "card_id": card.id,
                        "observed_at": observed_at,
                        "source": SOURCE,
                        "condition": price_series["condition"],
                        "grading_company": price_series["grading_company"],
                        "grade": price_series["grade"],
                        "price_type": PRICE_TYPE
                    }

                    existing_price = (
                        db.query(Price)
                        .filter_by(**identity)
                        .first()
                    )

                    if existing_price:
                        existing_price.price = Decimal(str(amount))
                        existing_price.currency = "USD"
                        existing_price.num_sales = None
                        existing_price.median_price = None
                        existing_price.min_price = None
                        existing_price.max_price = None
                        updated += 1
                    else:
                        new_price = Price(
                            **identity,
                            price=Decimal(str(amount)),
                            currency="USD"
                        )
                        db.add(new_price)
                        inserted += 1

        db.commit()

        print("Sample price history generated successfully!")
        print(f"Cards processed: {len(cards)}")
        print(f"Days per series: {DAYS}")
        print(f"Price type: {PRICE_TYPE}")
        print(f"Source: {SOURCE}")
        print(f"Observations inserted: {inserted}")
        print(f"Observations updated: {updated}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    load_sample_prices()
