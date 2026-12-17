from datetime import datetime, timezone

from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column,relationship

from database.base import Base

class DBUser(Base):
    __tablename__ = "users"

    id:Mapped[int] = mapped_column(primary_key=True)
    name:Mapped[str] = mapped_column(String(150), nullable=False)

    email:Mapped[str] = mapped_column(String(255), nullable=False, unique=True,index=True)
    password:Mapped[str] = mapped_column(String(255), nullable=False)
    role:Mapped[str] = mapped_column(String(50), nullable=False)
    is_active:Mapped[bool] = mapped_column(Boolean, default=True,nullable=False)
    created_at:Mapped[datetime] = mapped_column(DateTime(timezone=True),default=lambda: datetime.now(timezone.utc), nullable=False)
    refresh_tokens:Mapped[list["DBRefreshToken"]] = relationship(
        back_populates="user",
        cascade="all,delete-orphan",
        passive_deletes=True
    )