from datetime import datetime,timezone
from sqlalchemy import Integer,String,DateTime,ForeignKey
from sqlalchemy.orm import Mapped,mapped_column,relationship

from database.base import Base

class DBRefreshToken(Base):
    __tablename__ = "refresh_tokens"
    id:Mapped[int] = mapped_column(
          Integer,
          primary_key=True,
          autoincrement=True
    )
    user_id:Mapped[int] = mapped_column(
        ForeignKey("users.id",ondelete="CASCADE"),nullable=False,index=True
    )
    token_hash:Mapped[str] = mapped_column(
        String(255),unique=True,nullable=False
    )
    expires_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),default=lambda: datetime.now(timezone.utc), nullable=False
    )
    revoked_at:Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at:Mapped[datetime] = mapped_column(
        DateTime(timezone=True),default=lambda: datetime.now(timezone.utc), nullable=False
    )
    user:Mapped["DBUser"] = relationship(
        back_populates="refresh_tokens"
    )