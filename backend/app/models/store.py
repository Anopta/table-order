from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Store(TimestampMixin, Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    address: Mapped[str | None] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(20))
    business_hours: Mapped[str | None] = mapped_column(String(100))

    admins = relationship("Admin", back_populates="store", lazy="selectin")
    tables = relationship("Table", back_populates="store", lazy="selectin")
    categories = relationship("Category", back_populates="store", lazy="selectin")
