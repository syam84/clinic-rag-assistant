import pytest
from datetime import date,time
from models.patient import Patient
from models.db_appointment import DBAppointment

def test_appointment_creation(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    assert patient_info["id"] is not None

    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,23),time(10,45),'Fever'
    )
    assert appointment["id"] is not None
    assert appointment["patient"] == "Rahul"
    assert appointment["date"] == date(2026,11,23)
    assert appointment["time"] == time(10,45)
    assert appointment["reason"] == "Fever"
    assert appointment["status"] == "Booked"
    assert appointment["notes"] is None

def test_appointment_creation_non_existing_patient(appointment_service):
    with pytest.raises(ValueError,match="Patient not found!"):
        appointment_service.create_appointment(
            999,date(2026,11,23),time(10,45),'Fever'
        )

def test_appointment_creation_with_soft_deleted_patient(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    assert patient_info["id"] is not None
    patient_service.soft_delete_patient(patient_info["id"])

    with pytest.raises(ValueError,match="Patient not found!"):
        appointment_service.create_appointment(
            patient_info["id"],date(2026,11,23),time(10,45),'Fever'
        )
def test_appointment_creation_and_retrieval(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    assert patient_info["id"] is not None
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(11,30),"Chest Pain"
    )
    appointment_info = appointment_service.get_appointment_by_id(appointment["id"])
    assert appointment_info["id"] == appointment["id"]
    assert appointment_info["patient"] == patient.name
    assert appointment_info["reason"] == "Chest Pain"
    assert appointment_info["status"] == "Booked"
    assert appointment_info["patient_id"] == patient_info["id"]
    assert appointment_info["date"] == date(2026, 11, 25)
    assert appointment_info["time"] == time(11, 30)

def test_appointment_that_not_exist(appointment_service):
    with pytest.raises(ValueError,match="Appointment not found!"):
        appointment_service.get_appointment_by_id(999)
def test_no_appointment_leaking_between_patients(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(11,30),"Chest Pain"
    )
    appointment_service.create_appointment(
            patient_info["id"],date(2026,11,23),time(10,30),"Chest Pain"
        )
    patient2 = Patient(
        "Arjun",
        30,
        "Male",
        "8861592626"
    )
    patient_info2 = patient_service.register_patient(patient2)
    appointment_service.create_appointment(
                patient_info2["id"],date(2026,11,24),time(10,30),"Fever"
            )
    appointments = appointment_service.get_appointment_by_patient(patient_info["id"])

    assert len(appointments) == 2
    
    for appointment in appointments:
        assert appointment["patient_id"] == patient_info["id"]

def test_a_patient_with_no_appointments(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointments = appointment_service.get_appointment_by_patient(patient_info["id"])

    assert len(appointments) == 0

def test_with_a_non_existing_patient(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    patient_service.soft_delete_patient(patient_info["id"])
    with pytest.raises(ValueError,match='Patient not found!'):
           appointment_service.get_appointment_by_patient(patient_info["id"])
    with pytest.raises(ValueError,match='Patient not found!'):
       appointment_service.get_appointment_by_patient(999)
def test_multiple_appointments_on_same_date(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(10,30),"Fever"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(11,30),"Chest Pain"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(12,30),"Cough"
                    )
    patient2 = Patient(
            "Arjun",
            30,
            "Male",
            "8861592626"
        )
    patient_info2 = patient_service.register_patient(patient2)
    appointment_service.create_appointment(
                    patient_info2["id"],date(2026,11,24),time(10,30),"Fever"
                )
    appointments = appointment_service.get_appointments_by_date(date(2026,11,24))
    assert len(appointments) == 4
def test_multiple_appointments_on_different_date(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(10,30),"Fever"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,25),time(11,30),"Chest Pain"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(12,30),"Cough"
                    )
    patient2 = Patient(
            "Arjun",
            30,
            "Male",
            "8861592626"
        )
    patient_info2 = patient_service.register_patient(patient2)
    appointment_service.create_appointment(
                    patient_info2["id"],date(2026,11,25),time(10,30),"Fever"
                )
    appointments1 = appointment_service.get_appointments_by_date(date(2026,11,24))
    assert len(appointments1) == 2
    appointments2 = appointment_service.get_appointments_by_date(date(2026,11,25))
    assert len(appointments2) == 2
def test_no_appointments_on_requested_date(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(10,30),"Fever"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(11,30),"Chest Pain"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(12,30),"Cough"
                    )
    appointments1 = appointment_service.get_appointments_by_date(date(2026,11,24))
    assert len(appointments1) == 3
    appointments2 = appointment_service.get_appointments_by_date(date(2026,11,25))
    assert appointments2 == []
def test_appointments_are_returned_in_chronological_order(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(10,30),"Fever"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(12,30),"Chest Pain"
                    )
    appointment_service.create_appointment(
                        patient_info["id"],date(2026,11,24),time(9,30),"Cough"
                    )
    appointments = appointment_service.get_appointments_by_date(date(2026,11,24))
    actual_times = [a["time"] for a in appointments]

    assert len(appointments) == 3
    assert actual_times == sorted(actual_times)
def test_reschedule_an_existing_appointment(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    assert appointment["date"] == date(2026,11,25)
    assert appointment["time"] == time(9,30)

    updated_appointment = appointment_service.reschedule_appointment(appointment["id"],date(2026,11,26),time(10,45))
    assert updated_appointment["date"] == date(2026,11,26)
    assert updated_appointment["time"] == time(10,45)
def test_rescheduling_non_existing_appointment(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    assert appointment["date"] == date(2026,11,25)
    assert appointment["time"] == time(9,30)

    with pytest.raises(ValueError,match="Appointment not found!"):
        appointment_service.reschedule_appointment(999,date(2026,11,26),time(10,45))
def test_rescheduling_visited_appointment(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    
    db_appointment = appointment_service.db.get(DBAppointment, appointment["id"])
    db_appointment.status = "Visited"

    with pytest.raises(ValueError,match="Appointment cannot be rescheduled!"):
        appointment_service.reschedule_appointment(appointment["id"],date(2026,11,26),time(10,45))
def test_rescheduling_cancelled_appointment(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    db_appointment = appointment_service.db.get(DBAppointment, appointment["id"])
    db_appointment.status = "Cancelled"

    with pytest.raises(ValueError,match="Appointment cannot be rescheduled!"):
        appointment_service.reschedule_appointment(appointment["id"],date(2026,11,26),time(10,45))

def test_reschedule_appointment_remaining_data(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever","Patient has mild fever"
    )
    assert appointment["date"] == date(2026,11,25)
    assert appointment["time"] == time(9,30)

    updated_appointment = appointment_service.reschedule_appointment(appointment["id"],date(2026,11,26),time(10,45))
    assert updated_appointment["date"] == date(2026,11,26)
    assert updated_appointment["time"] == time(10,45)
    assert updated_appointment["patient_id"] == patient_info["id"]
    assert updated_appointment["reason"] == "Fever"
    assert updated_appointment["notes"] == "Patient has mild fever"
    assert updated_appointment["id"] == appointment["id"]
    assert updated_appointment["status"] == "Booked"
def test_update_appointment_status_valid_transitions(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever","Patient has mild fever"
    )
    updated = appointment_service.update_appointment_status(
        appointment["id"], 'Visited'
    )

    assert updated["id"] == appointment["id"]
    assert updated["patient_id"] == patient_info["id"]
    assert updated["status"] == 'Visited'
def test_update_appointment_status_to_missed(appointment_service, patient_service, patient):
    patient_info = patient_service.register_patient(patient)

    appointment = appointment_service.create_appointment(
        patient_info["id"],
        date(2026, 11, 25),
        time(9, 30),
        "Fever"
    )

    updated = appointment_service.update_appointment_status(
        appointment["id"], "Missed"
    )

    assert updated["id"] == appointment["id"]
    assert updated["status"] == "Missed"
def test_update_appointment_status_invalid_transitions(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever","Patient has mild fever"
    )
    with pytest.raises(ValueError,match="Undefined status value!"):
        appointment_service.update_appointment_status(
            appointment["id"], 'Hidden'
        )
def test_update_appointment_status_with_wrong_appointment_id(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever","Patient has mild fever"
    )
    with pytest.raises(ValueError,match="Appointment not found!"):
        appointment_service.update_appointment_status(
            999, 'Visited'
        )
def test_update_appointment_status_with_non_booked_status(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    db_appointment = appointment_service.db.get(DBAppointment, appointment["id"])
    db_appointment.status = "Cancelled"

    with pytest.raises(ValueError,match="Appointment status cannot be changed!"):
       appointment_service.update_appointment_status(
            appointment["id"], 'Visited'
        )
def test_update_appointment_status_with_empty_status(appointment_service,patient_service,patient):
    patient_info = patient_service.register_patient(patient)
    appointment = appointment_service.create_appointment(
        patient_info["id"],date(2026,11,25),time(9,30),"Fever"
    )
    with pytest.raises(ValueError,match="Status value is mandatory!"):
       appointment_service.update_appointment_status(
            appointment["id"], None
        )
def test_update_appointment_status_preserves_other_details(appointment_service, patient_service, patient):
    patient_info = patient_service.register_patient(patient)

    appointment = appointment_service.create_appointment(
        patient_info["id"],
        date(2026, 11, 25),
        time(9, 30),
        "Fever",
        "Patient has mild fever"
    )

    updated = appointment_service.update_appointment_status(
        appointment["id"], "Visited"
    )

    assert updated["id"] == appointment["id"]
    assert updated["patient_id"] == patient_info["id"]
    assert updated["date"] == date(2026, 11, 25)
    assert updated["time"] == time(9, 30)
    assert updated["reason"] == "Fever"
    assert updated["notes"] == "Patient has mild fever"
    assert updated["status"] == "Visited"
