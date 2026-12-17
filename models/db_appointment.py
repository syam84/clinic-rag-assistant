from datetime import date,time

from sqlalchemy import Integer,String,Date,Time,Text,ForeignKey,Index
from sqlalchemy.orm import Mapped,mapped_column,relationship
from models.db_patient import DBPatient

from database.base import Base

class DBAppointment(Base):
    __tablename__ = "appointments"
    __table_args__ = (
        Index("idx_appointment_date_time", "appointment_date", "appointment_time"),
    )

    id:Mapped[int] = mapped_column(
        Integer,primary_key=True,autoincrement=True
    )
    patient_id:Mapped[int] = mapped_column(
        ForeignKey("patients.id"),nullable=False,index=True
    )
    appointment_date:Mapped[date] = mapped_column(
        Date,nullable=False
    )
    appointment_time:Mapped[time] = mapped_column(
        Time,nullable=False
    )
    reason:Mapped[str] = mapped_column(
        String(255),nullable=False
    )
    notes:Mapped[str|None] = mapped_column(
        Text,nullable=True
    )
    status:Mapped[str] = mapped_column(
        String(20),nullable=False,default="Booked"
    )
    patient:Mapped["DBPatient"] = relationship(
        back_populates="appointments"
    )
