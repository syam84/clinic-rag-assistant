import pytest
from datetime import date, time
from sqlalchemy.exc import IntegrityError

from models.db_patient import DBPatient
from models.db_appointment import DBAppointment

def test_appointment_creation(test_session_factory):
    with test_session_factory() as session:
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

            assert appointment1.patient.name == 'Relationship Test'
            assert len(patient.appointments) == 2
            assert appointment1.status == 'Booked'
def test_appointment_creation_failure(test_session_factory):
    with test_session_factory() as session:
        with pytest.raises(IntegrityError) as exc_info:
            with session.begin():
                appointment = DBAppointment(
                                patient_id=999,
                                appointment_date=date(2026, 11, 25),
                                appointment_time=time(10, 30),
                                reason="General checkup"
                            )
                session.add(appointment)
                
                session.flush()

        assert (
               "(sqlite3.IntegrityError) FOREIGN KEY constraint failed" in str(exc_info.value)
            )