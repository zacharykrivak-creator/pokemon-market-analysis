
from datetime import date

from sqlalchemy import String, Integer, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CardSet(Base):
    __tablename__ = "sets"

    # Provider's set ID, such as "base1"
    id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    series: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    release_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    total_cards: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    # One set can contain many individual card printings
    cards: Mapped[list["Card"]] = relationship(
        back_populates="card_set"
    )
