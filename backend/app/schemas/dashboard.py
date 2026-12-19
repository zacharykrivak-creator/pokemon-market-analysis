
from datetime import datetime
from pydantic import BaseModel


class DashboardCard(BaseModel):
    card_id: str
    name: str
    set_name: str
    image_url: str | None
    current_price: float
    change_pct: float
    last_updated: datetime


class DashboardResponse(BaseModel):
    data_source: str
    most_valuable: list[DashboardCard]
    gainers: list[DashboardCard]
    losers: list[DashboardCard]
    recently_updated: list[DashboardCard]
