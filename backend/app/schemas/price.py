
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PriceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    card_id: str
    observed_at: datetime
    source: str
    condition: str
    grading_company: str | None = None
    grade: Decimal | None = None
    price_type: str
    price: Decimal
    currency: str
    num_sales: int | None = None
    median_price: Decimal | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None


class PriceSummaryResponse(BaseModel):
    current_price: float
    earliest_price: float
    percent_change: float | None
    min_price: float
    max_price: float
    mean_price: float
    median_price: float
    observation_count: int