from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

from app.services.analytics import calculate_price_summary


def test_price_summary_calculations():
    prices = [
        SimpleNamespace(
            observed_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
            price=Decimal("100.00")
        ),
        SimpleNamespace(
            observed_at=datetime(2026, 1, 2, tzinfo=timezone.utc),
            price=Decimal("110.00")
        ),
        SimpleNamespace(
            observed_at=datetime(2026, 1, 3, tzinfo=timezone.utc),
            price=Decimal("120.00")
        )
    ]

    result = calculate_price_summary(prices)

    assert result["current_price"] == 120.0
    assert result["earliest_price"] == 100.0
    assert result["percent_change"] == 20.0
    assert result["min_price"] == 100.0
    assert result["max_price"] == 120.0
    assert result["mean_price"] == 110.0
    assert result["median_price"] == 110.0
    assert result["observation_count"] == 3