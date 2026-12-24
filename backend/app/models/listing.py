
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    DateTime,
    Numeric,
    Date,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Listing(Base):
    __tablename__ = "listings"

    __table_args__ = (
        UniqueConstraint(
            "ebay_item_id",
            "snapshot_date",
            name="uq_listing_snapshot",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    ebay_item_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    card_id: Mapped[str | None] = mapped_column(
        String(100),
        ForeignKey("cards.id"),
        nullable=True
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="USD"
    )

    shipping_cost: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    condition_raw: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    condition: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True
    )

    grading_company: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    grade: Mapped[Decimal | None] = mapped_column(
        Numeric(3, 1),
        nullable=True
    )

    listing_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    match_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="PENDING"
    )

    match_reason: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    item_url: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    snapshot_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).date()
    )

    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
