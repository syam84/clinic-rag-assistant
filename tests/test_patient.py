import pytest
from models.patient import Patient

def test_patient_creation():
    with pytest.raises(ValueError) as exc_info:
          Patient("Anil", -5, "Male", "9876543211")

    assert str(exc_info.value) == "Age must be greater than zero"

def test_patient_invalid_gender():
     with pytest.raises(ValueError,match="Invalid Gender specified"):
          Patient("Rahul",35,"NoGender","9876543211")

def test_patient_empty_name():
     with pytest.raises(ValueError,match="Patient Name cannot be empty"):
          Patient(None,35,"Male","9876543211")

def test_patient_empty_phone():
     with pytest.raises(ValueError,match="Patient Phone cannot be empty"):
          Patient("Rahul",35,"Male",None)

def test_invalid_patient_email():
     with pytest.raises(ValueError,match="Invalid email address"):
          Patient("Rahul",35,"Male","9876543211","wrong_email")

def test_valid_patient_creation(patient):
    assert patient.name == "Rahul" 
    assert patient.age == 35 
    assert patient.gender == 'Male'

def test_patient_optional_fields():
    patient = Patient(
        "Anil",
        40,
        None,
        "9876543211",
        None
    )

    assert patient.gender is None
    assert patient.email is None

          