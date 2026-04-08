from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Index, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.models.base import Base


class OrderHistory(Base):
    __tablename__ = "order_history"
    __table_args__ = (
        Index("ix_history_store_table", "store_id", "table_id", "created_at"),
        Index("ix_history_store_date", "store_id", "created_at"),
        Index("ix_history_retention", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    store_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("stores.id"), nullable=False
    )
    table_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tables.id"), nullable=False
    )
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    order_data: Mapped[dict] = mapped_column(JSON, nullable=False)
    session_started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    session_completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
