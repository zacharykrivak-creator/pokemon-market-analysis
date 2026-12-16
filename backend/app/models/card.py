
from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Card(Base):
    __tablename__ = "cards"

    # Prevent duplicate imports from the same provider
    __table_args__ = (
        UniqueConstraint(
            "source",
            "source_id",
            name="uq_cards_source_source_id"
        ),
    )

    # Unique printing ID, such as "base1-4"
    id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    # Connect this printing to its set
    set_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("sets.id"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    number: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    rarity: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    source: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Relationship back to the set
    card_set: Mapped["CardSet"] = relationship(
        back_populates="cards"
    )

    prices: Mapped[list["Price"]] = relationship(
    back_populates="card"
    )
