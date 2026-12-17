from datetime import datetime,timezone
from sqlalchemy import select,exists,func
from sqlalchemy.orm import Session

from models.db_patient import DBPatient
from models.db_appointment import DBAppointment

class PatientService:
    def __init__(self, db: Session):
        self.db = db

    def register_patient(self, patient):
        try:
            db_patient = DBPatient(
                name=patient.name,
                age=patient.age,
                gender=patient.gender,
                phone=patient.phone,
                email=patient.email
            )

            self.db.add(db_patient)

            # Send INSERT to the database and generate the ID
            self.db.flush()

            result = {
                "id": db_patient.id,
                "name": db_patient.name,
                "age": db_patient.age,
                "gender": db_patient.gender,
                "phone": db_patient.phone,
                "email": db_patient.email,
            }

            # Permanently commit the transaction
            self.db.commit()

            return result

        except Exception:
            self.db.rollback()
            raise

    def get_patient_by_id(self, patient_id):
        statement = select(DBPatient).where(
            DBPatient.id == patient_id,
            DBPatient.deleted_at.is_(None),
        )
        patient = self.db.scalar(statement)
        
        if patient is None:
            raise ValueError("Patient not found!")

        return {
            "id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "phone": patient.phone,
            "email": patient.email,
            "deleted_at":patient.deleted_at
        }

    def get_all_patients(self,skip: int = 0, limit: int = 10,term: str | None = None):
        statement = select(DBPatient).where(
            DBPatient.deleted_at.is_(None)
        )
        if term:
            search_term = f"%{term}%"
            statement = statement.where(
                DBPatient.name.ilike(search_term) |
                DBPatient.phone.ilike(search_term) 
            )
        statement = statement.offset(skip).limit(limit).order_by(DBPatient.id)
        patients = self.db.scalars(statement).all()

        return [
            {
                "id": patient.id,
                "name": patient.name,
                "age": patient.age,
                "gender": patient.gender,
                "phone": patient.phone,
                "email": patient.email
            }
            for patient in patients
        ]

   
    def update_patient(self, patient_id, updated_patient):
        try:
            statement = select(DBPatient).where(
                            DBPatient.id == patient_id,
                            DBPatient.deleted_at.is_(None),
                        )
            patient = self.db.scalar(statement)

            if patient is None:
                raise ValueError("Patient not found!")

            if hasattr(updated_patient, "model_dump"):
                # Pydantic model from FastAPI PATCH request
                updated_data = updated_patient.model_dump(exclude_unset=True)
            else:
                # Normal domain Patient object from existing service tests
                updated_data = {
                    "name": updated_patient.name,
                    "age": updated_patient.age,
                    "gender": updated_patient.gender,
                    "phone": updated_patient.phone,
                    "email": updated_patient.email
                }


            for field, value in updated_data.items():
                setattr(patient, field, value)

            self.db.flush()
            result = {
                "id": patient.id,
                "name": patient.name,
                "age": patient.age,
                "gender": patient.gender,
                "phone": patient.phone,
                "email": patient.email
            }

            self.db.commit()

            return result

        except Exception:
            self.db.rollback()
            raise

    def soft_delete_patient(self, patient_id):
        try:
            patient = self.db.get(DBPatient, patient_id)
            
            if patient is None:
                raise ValueError("Patient details not found!")
            elif patient.deleted_at is not None:
                raise ValueError("Patient is already deleted")
            
            has_appointments = self.db.scalar(
                select(exists().where(
                    DBAppointment.patient_id == patient_id
                ))
            )
            if has_appointments:
                raise ValueError("Patient has appointment history and cannot be deleted")
            
            patient.deleted_at = datetime.now(timezone.utc)

            deleted_patient = {
                "id": patient.id,
                "name": patient.name,
                "deleted_at": patient.deleted_at
            }
            self.db.commit()
            return deleted_patient
        except Exception:
            self.db.rollback()
            raise
    def restore_patient(self,patient_id):
        try:
            patient = self.db.get(DBPatient,patient_id)
            if patient is None:
                raise ValueError("Patient details not found!")
            elif patient.deleted_at is None:
                raise ValueError("Patient is not deleted")
            patient.deleted_at = None;
            restored_patient = {
                    "id": patient.id,
                    "name": patient.name,
                    "deleted_at": patient.deleted_at
                }
            self.db.commit()
            return restored_patient
        except Exception:
            self.db.rollback()
            raise
    def get_total_patients(self, term=None):
        statement = (
            select(func.count(DBPatient.id))
            .select_from(DBPatient)
            .where(DBPatient.deleted_at.is_(None))
        )
        if term:
            search_term = f"%{term}%"
            statement = statement.where(
                DBPatient.name.ilike(search_term) |
                DBPatient.phone.ilike(search_term)
            )
        total = self.db.scalar(statement)
        return total
