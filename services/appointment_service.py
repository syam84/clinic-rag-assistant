from sqlalchemy import select,func
from sqlalchemy.orm import joinedload,Session
from models.db_patient import DBPatient
from models.db_appointment import DBAppointment

class AppointmentService:
    def __init__(self, db: Session):
        self.db = db

    def create_appointment(self, patient_id, appointment_date, appointment_time, reason, notes=None):
        try:
            statement = select(DBPatient).where(
                DBPatient.id == patient_id,
                DBPatient.deleted_at.is_(None)
            )
            patient = self.db.scalar(statement)
            if patient is None:
                raise ValueError("Patient not found!")
            db_appointment = DBAppointment(
                patient_id = patient_id,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                reason=reason,
                notes=notes
            )
            self.db.add(db_appointment)
            self.db.flush()

            result = {
                "id": db_appointment.id,
                "patient_id":db_appointment.patient_id,
                "patient": db_appointment.patient.name,
                "date": db_appointment.appointment_date,
                "time":db_appointment.appointment_time,
                "reason":db_appointment.reason,
                "notes":db_appointment.notes,
                "status":db_appointment.status
            }
            self.db.commit()
            return result
        except Exception:
            self.db.rollback()
            raise

    def get_appointment_by_id(self,appointment_id):
        appointment = self.db.get(DBAppointment, appointment_id)
        if appointment is None:
                raise ValueError("Appointment not found!")

        return{
                "id":appointment.id,
                "patient_id":appointment.patient_id,
                "patient":appointment.patient.name,
                "date":appointment.appointment_date,
                "time":appointment.appointment_time,
                "reason":appointment.reason,
                "notes":appointment.notes,
                "status":appointment.status
        }
         
    def get_appointment_by_patient(self,patient_id,skip:int=0,limit:int=10):
        statement = select(DBPatient).where(
            DBPatient.id == patient_id,
            DBPatient.deleted_at.is_(None)
        )
        patient = self.db.scalar(statement)
        if patient is None:
            raise ValueError("Patient not found!")
        
        statement = select(DBAppointment).options(
                joinedload(DBAppointment.patient)
        ).where(
            DBAppointment.patient_id == patient_id
        )
        appointments = self.db.scalars(statement).all()
        return[
                {
                    "id":appointment.id,
                    "patient_id":appointment.patient_id,
                    "patient":appointment.patient.name,
                    "date":appointment.appointment_date,
                    "time":appointment.appointment_time,
                    "reason":appointment.reason,
                    "notes":appointment.notes,
                    "status":appointment.status
                }
                for appointment in appointments
        ]
    
    def get_appointments_by_date(self, appointment_date,skip:int=0,limit:int=10):
        statement = select(DBAppointment).options(
             joinedload(DBAppointment.patient)
        ).where(
            DBAppointment.appointment_date == appointment_date
        ).offset(skip).limit(limit).order_by(
            DBAppointment.appointment_time,
            DBAppointment.id
        )
        appointments = self.db.scalars(statement).all()
        return[
                {
                    "id":appointment.id,
                    "patient_id":appointment.patient_id,
                    "patient":appointment.patient.name,
                    "date":appointment.appointment_date,
                    "time":appointment.appointment_time,
                    "reason":appointment.reason,
                    "notes":appointment.notes,
                    "status":appointment.status
                }
                for appointment in appointments
        ]
    def reschedule_appointment(self,appointment_id, new_date=None, new_time=None):
        try:
            db_appointment = self.db.get(DBAppointment, appointment_id)
            if db_appointment is None:
                    raise ValueError("Appointment not found!")
            if db_appointment.status != "Booked":
                    raise ValueError("Appointment cannot be rescheduled!")
            if new_date is None and new_time is None:
                raise ValueError("New date or time must be provided!")
            if(new_date is not None):
                db_appointment.appointment_date = new_date
            if(new_time is not None):
                db_appointment.appointment_time = new_time

            self.db.flush()
            result = {
                "id": db_appointment.id,
                "patient_id":db_appointment.patient_id,
                "patient": db_appointment.patient.name,
                "date": db_appointment.appointment_date,
                "time":db_appointment.appointment_time,
                "reason":db_appointment.reason,
                "notes":db_appointment.notes,
                "status":db_appointment.status
            }
            self.db.commit()
            return result
        except Exception:
             self.db.rollback()
             raise
        
    def update_appointment_status(self,appointment_id, new_status):
        try:
            allowed_statuses = ('Visited','Cancelled','Missed')
            db_appointment = self.db.get(DBAppointment, appointment_id)
            if db_appointment is None:
                    raise ValueError("Appointment not found!")
            if db_appointment.status != "Booked":
                    raise ValueError("Appointment status cannot be changed!")
            if new_status is None:
                raise ValueError("Status value is mandatory!")
            if new_status not in allowed_statuses:
                    raise ValueError("Undefined status value!")
            db_appointment.status = new_status
            self.db.flush()
            result = {
                "id": db_appointment.id,
                "patient_id":db_appointment.patient_id,
                "patient": db_appointment.patient.name,
                "date": db_appointment.appointment_date,
                "time":db_appointment.appointment_time,
                "reason":db_appointment.reason,
                "notes":db_appointment.notes,
                "status":db_appointment.status
            }
            self.db.commit()
            return result
        except Exception:
            self.db.rollback()
            raise
    def appointment_count_by_date(self,appointment_date):
        statement = select(func.count(DBAppointment.id)).where(
            DBAppointment.appointment_date == appointment_date
        )
        count = self.db.scalar(statement)
        return count

                   

