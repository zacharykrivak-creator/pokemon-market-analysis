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