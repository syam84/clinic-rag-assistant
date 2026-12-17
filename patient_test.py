from models.patient import Patient
from services.patient_service import PatientService
# Valid patient
patient1 = Patient(101, " Rahul ", 35, "Male", "9876543210")


patient2 = Patient(102, "Anil", 42, None, "9876543211", None)

patientService = PatientService();
patientService.register_patient(patient1)
patientService.register_patient(patient2)
try:
    patientDetails = patientService.get_patient_by_id(patient1.id)
    print(patientDetails)

except ValueError as error:
    print(f"Patient fetch failed: {error}")

try:
    patientDetails = patientService.delete_patient(25)
    print(patientDetails)

except ValueError as error:
    print(f"Patient fetch failed: {error}")

print(patientService.get_all_patients())

updated_patient = Patient(
    101,
    "Rahul Kumar",
    36,
    "Male",
    "9999999999"
)

patientService.update_patient(101, updated_patient)

print(patientService.get_patient_by_id(101))