
from datetime import date, time

from database.connection import SessionLocal
from models.db_patient import DBPatient
from models.db_appointment import DBAppointment
from database.base import Base
from database.connection import engine

Base.metadata.create_all(bind=engine)

with SessionLocal() as session:
    with session.begin():
        patient = DBPatient(
            name="Relationship Test",
            age=35,
            gender="Male",
            phone="9876543210"
        )

        session.add(patient)
        session.flush()

        appointment1 = DBAppointment(
            patient_id=patient.id,
            appointment_date=date(2026, 11, 25),
            appointment_time=time(10, 30),
            reason="General checkup"
        )

        appointment2 = DBAppointment(
            patient_id=patient.id,
            appointment_date=date(2026, 11, 27),
            appointment_time=time(11, 30),
            reason="Follow-up"
        )

        session.add_all([appointment1, appointment2])

        session.flush()

        print("Patient:", patient.name)
        print("Number of appointments:", len(patient.appointments))

        print("First appointment patient:", appointment1.patient.name)
