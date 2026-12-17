from datetime import datetime
from sqlalchemy import Integer,String,DateTime
from sqlalchemy.orm import Mapped,mapped_column,relationship

from database.base import Base

class DBPatient(Base):

    __tablename__ = "patients"

    id:Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name:Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    age:Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    gender:Mapped[str] = mapped_column(
        String(20),
        nullable=True
    )
    phone:Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )
    email:Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )
    deleted_at:Mapped[datetime|None] = mapped_column(
        DateTime,nullable=True,default=None
    )
    appointments:Mapped[list["DBAppointment"]] = relationship(
        back_populates="patient"
    )