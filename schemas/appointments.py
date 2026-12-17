from datetime import date, time
from pydantic import BaseModel


class AppointmentCreate(BaseModel):
    patient_id: int
    appointment_date: date
    appointment_time: time
    reason: str
    notes: str | None = None


class AppointmentResponse(BaseModel):
    id: int
    patient_id: int
    patient: str
    date: date
    time: time
    reason: str
    notes: str | None = None
    status: str

class AppointmentReschedule(BaseModel):
    new_date:date | None = None
    new_time:time | None=None

class AppointmentStatusUpdate(BaseModel):
    new_status:str

class AppointmentPaginationResponse(BaseModel):
    data: list[AppointmentResponse]
    total: int
    page: int
    per_page: int
    last_page: int