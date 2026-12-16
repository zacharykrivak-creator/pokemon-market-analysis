
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    DateTime,
    Numeric,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Price(Base):
    __tablename__ = "prices"

    __table_args__ = (
        UniqueConstraint(
            "card_id",
            "observed_at",
            "source",
            "condition",
            "grading_company",
            "grade",
            "price_type",
            name="uq_price_observation",
            postgresql_nulls_not_distinct=True
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    card_id: Mapped[str] = mapped_column(
        String(100),
        ForeignKey("cards.id"),
        nullable=False
    )

    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    condition: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    grading_company: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    grade: Mapped[Decimal | None] = mapped_column(
        Numeric(3, 1),
        nullable=True
    )

    price_type: Mapped[str] = mapped_column(
        String(20),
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

    num_sales: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    median_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    min_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    max_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True
    )

    card: Mapped["Card"] = relationship(
        back_populates="prices"
    )
