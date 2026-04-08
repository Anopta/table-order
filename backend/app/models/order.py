from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class OrderStatus(str, PyEnum):
    PENDING = "pending"
    PREPARING = "preparing"
    COMPLETED = "completed"


VALID_STATUS_TRANSITIONS = {
    OrderStatus.PENDING: {OrderStatus.PREPARING},
    OrderStatus.PREPARING: {OrderStatus.COMPLETED},
    OrderStatus.COMPLETED: set(),
}


class Order(TimestampMixin, Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_order_total_positive"),
        UniqueConstraint("store_id", "order_number", name="uq_order_store_number"),
        Index("ix_order_store_listing", "store_id", "is_deleted", "created_at"),
        Index("ix_order_session", "session_id", "is_deleted"),
        Index("ix_order_table", "table_id", "is_deleted"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    store_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("stores.id"), nullable=False
    )
    table_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tables.id"), nullable=False
    )
    session_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("table_sessions.id"), nullable=False
    )
    order_number: Mapped[str] = mapped_column(String(20), nullable=False)
    total_amount: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=OrderStatus.PENDING.value
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    session = relationship("TableSession", back_populates="orders")
    items = relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )
