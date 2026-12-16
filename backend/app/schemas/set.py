
from datetime import date

from pydantic import BaseModel, ConfigDict


class SetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    series: str | None = None
    release_date: date | None = None
    total_cards: int | None = None
    image_url: str | None = None
