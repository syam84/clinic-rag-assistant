from datetime import date,time
import pytest
from models.patient import Patient
from services.patient_service import PatientService
from models.db_patient import DBPatient
from models.db_appointment import DBAppointment

def test_register_patient(patient_service, patient):
    result = patient_service.register_patient(patient)

    assert result["id"] is not None
    assert result["name"] == "Rahul"

    patient_details = patient_service.get_patient_by_id(result["id"])

    assert patient_details["id"] == result["id"]
    assert patient_details["name"] == "Rahul"

def test_get_missing_patient(patient_service):
    with pytest.raises(ValueError) as exc_info:
           patient_service.get_patient_by_id(999)
   
    assert str(exc_info.value) == "Patient not found!"

def test_update_patient_success(patient_service, patient):
    result = patient_service.register_patient(patient)

    updated_patient = Patient(
        "Rahul Kumar",
        40,
        "Male",
        "8861592626"
    )

    patient_service.update_patient(result["id"], updated_patient)

    patient_details = patient_service.get_patient_by_id(result["id"])

    assert patient_details["name"] == "Rahul Kumar"
    assert patient_details["age"] == 40
    assert patient_details["phone"] == "8861592626"

def test_update_patient_id_mismatch(patient_service,patient):
    patient_service.register_patient(patient)
    updated_patient = Patient(
        "Rahul Kumar",
        40,
        "Male",
        "8861592626"
    )
    with pytest.raises(ValueError,match="Patient not found!"):
         patient_service.update_patient(101,updated_patient)


def test_new_patient_deleted_at_is_none(patient_service, patient,):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
    
    retrieved_patient = patient_service.db.get(DBPatient,patient_id)
    assert retrieved_patient is not None
    assert retrieved_patient.deleted_at is None
def test_soft_delete_patient_success(patient_service,patient):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
    deleted_patient_info = patient_service.soft_delete_patient(patient_id)

    assert deleted_patient_info["deleted_at"] is not None
    with pytest.raises(ValueError,match="Patient not found!"):
        patient_service.get_patient_by_id(result["id"])
   
def test_soft_delete_patient_with_appointments(patient_service,patient):
    result = patient_service.register_patient(patient)
    
    appointment = DBAppointment(
        patient_id = result["id"],
        appointment_date=date(2026, 11, 25),
        appointment_time=time(10, 30),
        reason="General checkup"
    )
    patient_service.db.add(appointment)
    patient_service.db.commit()
    with pytest.raises(ValueError,match="Patient has appointment history and cannot be deleted"):
        patient_service.soft_delete_patient(result["id"])
def test_soft_delete_already_deleted_patient(patient_service,patient):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
    deleted_patient_info = patient_service.soft_delete_patient(patient_id)

    assert deleted_patient_info["deleted_at"] is not None

    with pytest.raises(ValueError,match="Patient is already deleted"):
            patient_service.soft_delete_patient(result["id"])
def test_restore_patient_success(patient_service,patient):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
    deleted_patient_info = patient_service.soft_delete_patient(patient_id)

    assert deleted_patient_info["deleted_at"] is not None

    restored_patient = patient_service.restore_patient(patient_id)
    assert restored_patient["deleted_at"] is None
def test_restore_patient_failure(patient_service,patient):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
   
    with pytest.raises(ValueError,match="Patient is not deleted"):
        patient_service.restore_patient(patient_id)
def test_restore_patient_not_exist(patient_service,patient):
    
    with pytest.raises(ValueError,match="Patient details not found!"):
        patient_service.restore_patient(999)

def test_get_all_patients(patient_service,patient):
    patient1 = patient_service.register_patient(patient)
    patient2_data = Patient(
        "Arun",37,"Male","87954562137"
    )
    patient2 = patient_service.register_patient(patient2_data)

    patient_service.soft_delete_patient(patient1['id'])

    all_patients = patient_service.get_all_patients()

    assert len(all_patients) == 1
    assert all_patients[0]['name'] == 'Arun'
    assert all_patients[0]['id'] == patient2['id']
def test_update_deleted_patient(patient_service, patient):
    result = patient_service.register_patient(patient)
    patient_id = result["id"]
    patient_service.soft_delete_patient(patient_id)
    updated_patient = Patient(
            "Rahul Kumar",
            40,
            "Male",
            "8861592626"
        )
    with pytest.raises(ValueError,match="Patient not found!"):
            patient_service.update_patient(patient_id,updated_patient)
def test_patient_count(patient_service):
    for i in range(5):
        patient_data = Patient(
                  f"Patient-{i}",37,"Male","87954562137"
              )
        patient_info = patient_service.register_patient(patient_data)

    assert patient_service.get_total_patients() == 5

    patient_service.soft_delete_patient(patient_info['id'])

    assert patient_service.get_total_patients() == 4
def test_get_searched_patients(patient_service,patient):
    patient1 = patient_service.register_patient(patient)
    patient2_data = Patient(
        "Arun",37,"Male","87954562137"
    )
    patient2 = patient_service.register_patient(patient2_data)


    all_patients = patient_service.get_all_patients(term="Arun")

    assert len(all_patients) == 1
    assert all_patients[0]['name'] == 'Arun'
    assert all_patients[0]['id'] == patient2['id']

    all_patients = patient_service.get_all_patients(term="3210")

    assert len(all_patients) == 1
    assert all_patients[0]['name'] == 'Rahul'
    assert all_patients[0]['phone'] == '9876543210'

    result = patient_service.get_all_patients(term="Unknown")
    assert result == []