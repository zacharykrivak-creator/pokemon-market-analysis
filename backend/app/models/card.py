
import uuid

from datetime import date

from sqlalchemy import (
    String,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid, Date

from app.database import Base


class Card(Base):
    __tablename__ = "cards"

    __table_args__ = (
        UniqueConstraint(
            "api_source",
            "api_source_id",
            name="uq_cards_api_source_id"
        ),
    )

    # Unique ID for this individual card printing
    printing_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    # Connect card to its set
    set_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        ForeignKey("sets.set_id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    card_number: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    rarity: Mapped[str | None] = mapped_column(String(50))

    variant: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="standard"
    )

    image_url: Mapped[str | None] = mapped_column(String(500))

    # External API identification
    api_source: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    api_source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Relationship with the set
    card_set: Mapped["CardSet"] = relationship(
        back_populates="cards"
    )
