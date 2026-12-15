
import uuid

from datetime import date
from sqlalchemy import String, Integer, Date, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid

from app.database import Base


class CardSet(Base):
    __tablename__ = "sets"

    __table_args__ = (
        UniqueConstraint(
            "api_source",
            "api_source_id",
            name="uq_sets_api_source_id"
        ),
    )

    set_id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    series: Mapped[str | None] = mapped_column(String(150))
    release_date: Mapped[Date | None] = mapped_column(Date)
    total_cards: Mapped[int | None] = mapped_column(Integer)

    # External API identification
    api_source: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    api_source_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Relationship with individual cards
    cards: Mapped[list["Card"]] = relationship(
        back_populates="card_set"
    )
