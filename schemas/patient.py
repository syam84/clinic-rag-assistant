from pydantic import BaseModel, EmailStr


class PatientCreate(BaseModel):
    name: str
    age: int
    gender: str | None = None
    phone: str
    email: EmailStr | None = None

class PatientResponse(BaseModel):
    id: int
    name: str
    age: int 
    gender: str | None
    phone: str
    email: str | None

class PatientUpdate(BaseModel):
    name: str | None = None
    age: int | None = None
    gender: str | None = None
    phone: str | None = None
    email: EmailStr | None = None

class PatientPaginationResponse(BaseModel):
    data: list[PatientResponse]
    total: int
    page: int
    per_page: int
    last_page: int