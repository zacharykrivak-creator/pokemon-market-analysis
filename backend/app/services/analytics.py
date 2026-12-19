
import pandas as pd


def calculate_price_summary(prices):
    if not prices:
        return None

    df = pd.DataFrame([
        {
            "observed_at": price.observed_at,
            "price": float(price.price)
        }
        for price in prices
    ])

    df = df.sort_values("observed_at")

    earliest = df["price"].iloc[0]
    latest = df["price"].iloc[-1]

    pct_change = (
        (latest - earliest) / earliest * 100
        if earliest != 0
        else None
    )

    return {
        "current_price": latest,
        "earliest_price": earliest,
        "percent_change": pct_change,
        "min_price": df["price"].min(),
        "max_price": df["price"].max(),
        "mean_price": df["price"].mean(),
        "median_price": df["price"].median(),
        "observation_count": len(df)
    }


def compute_card_movers(
    session,
    price_type,
    condition="NM",
    days=30
):
    from app.models import Card, CardSet, Price

    # Retrieve prices for the selected raw market
    results = (
        session.query(
            Price.card_id,
            Price.observed_at,
            Price.price,
            Card.name,
            Card.image_url,
            CardSet.name.label("set_name")
        )
        .join(Card, Price.card_id == Card.id)
        .join(CardSet, Card.set_id == CardSet.id)
        .filter(
            Price.condition == condition,
            Price.grading_company.is_(None),
            Price.grade.is_(None),
            Price.price_type == price_type
        )
        .all()
    )

    # Handle an empty database result
    if not results:
        return []

    # Convert database results into a DataFrame
    df = pd.DataFrame([
        {
            "card_id": row.card_id,
            "observed_at": row.observed_at,
            "price": float(row.price),
            "name": row.name,
            "set_name": row.set_name,
            "image_url": row.image_url
        }
        for row in results
    ])

    df["observed_at"] = pd.to_datetime(
    df["observed_at"],
    utc=True
)

    movers = []

    # Process each card independently
    for card_id, group in df.groupby("card_id"):

        group = group.sort_values("observed_at")

        # Need at least two observations
        if len(group) < 2:
            continue

        # Latest observation
        latest = group.iloc[-1]

        current_price = latest["price"]
        last_updated = latest["observed_at"]

        # Find the observation closest to the target date
        target_date = last_updated - pd.Timedelta(days=days)

        historical = group.iloc[:-1].copy()

        historical["date_difference"] = (
            historical["observed_at"] - target_date
        ).abs()

        previous = historical.loc[
            historical["date_difference"].idxmin()
        ]

        # Require the historical observation to be
        # within 7 days of the target date.
        if previous["date_difference"] > pd.Timedelta(days=7):
            continue

        previous_price = previous["price"]

        # Avoid division by zero
        if previous_price == 0:
            continue

        # Calculate percentage change
        change_pct = (
            (current_price - previous_price)
            / previous_price
        ) * 100

        movers.append({
            "card_id": card_id,
            "name": latest["name"],
            "set_name": latest["set_name"],
            "image_url": latest["image_url"],
            "current_price": current_price,
            "change_pct": round(change_pct, 2),
            "last_updated": last_updated.to_pydatetime()
        })

    # Highest percentage gain first
    movers.sort(
        key=lambda card: card["change_pct"],
        reverse=True
    )

    return movers
