
from pydantic import BaseModel, ConfigDict


class CardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    set_id: str
    set_name: str
    number: str
    rarity: str | None = None
    image_url: str | None = None
    source: str
    source_id: str
