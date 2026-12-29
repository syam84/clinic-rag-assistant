import math
import secrets
from fastapi import FastAPI,Depends,HTTPException,status,Query,Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from models.patient import Patient
from services.patient_service import PatientService
from services.appointment_service import AppointmentService
from services.refresh_token_service import RefreshTokenService
from schemas.patient import PatientCreate,PatientResponse,PatientUpdate,PatientPaginationResponse
from schemas.refreshtoken import RefreshTokenRequest,RefreshTokenResponse,LoginTokenResponse
from schemas.appointments import AppointmentCreate,AppointmentResponse,AppointmentReschedule,AppointmentStatusUpdate,AppointmentPaginationResponse
from schemas.rag import RAGQuestionRequest,RAGAnswerResponse
from sqlalchemy.orm import Session
from database.dependencies import get_db
from datetime import date
from services.user_service import UserService
from schemas.user import UserCreate, UserResponse, UserLogin
from models.user import User
from starlette.middleware.sessions import SessionMiddleware
from api.auth import get_current_user,  require_role, verify_csrf_token,get_current_user_from_jwt
from models.db_user import DBUser
from fastapi.security import HTTPAuthorizationCredentials
from core.security import create_access_token,create_refresh_token
from rag.assistant import answer_question
from core.config import settings


def get_patient_service(db: Session = Depends(get_db)):
    return PatientService(db)

def get_appointment_service(db: Session = Depends(get_db)):
    return AppointmentService(db)
def get_user_service(db: Session = Depends(get_db)):
    return UserService(db)
def get_refresh_token_service(db:Session = Depends(get_db)):
    return RefreshTokenService(db)

app = FastAPI(
    title="Clinic Management API",
    description="API for managing clinic operations",
    version="1.0.0"
)
templates = Jinja2Templates(directory="templates")

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

app.add_middleware(
    SessionMiddleware,
    secret_key="temporary-development-secret",
    max_age=3600,
    same_site="lax",
    https_only=False
)

@app.get("/")
def home(request: Request):
    clinic_info = {
        "name": "ABC Clinic",
        "location": "Kozhikode",
        "total_doctors": 3,
        "is_open": True
    }
    doctors = [
        {"name": "Dr. Rahul", "speciality": "General Medicine"},
        {"name": "Dr. Anjali", "speciality": "Paediatrics"},
        {"name": "Dr. Arun", "speciality": "Cardiology"}
    ]
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"clinic_info": clinic_info, "doctors": doctors}
    )

@app.get("/patients",response_model=PatientPaginationResponse)
def get_patients(
    page:int=Query(1,ge=1),
    per_page:int=Query(10,ge=1,le=100),
    patient_service: PatientService = Depends(get_patient_service),
    current_user: DBUser = Depends(get_current_user)
    ):
    skip = (page - 1) * per_page 
    patients = patient_service.get_all_patients(skip=skip,limit=per_page)
    total = patient_service.get_total_patients()
    last_page = math.ceil(total / per_page)
    return {
        "data": patients,
        "total": total,
        "page": page,
        "per_page": per_page,
        "last_page": last_page
    }

@app.get("/api/patients",response_model=PatientPaginationResponse)
def get_patients(
    page:int=Query(1,ge=1),
    per_page:int=Query(10,ge=1,le=100),
    patient_service: PatientService = Depends(get_patient_service),
    current_user: DBUser = Depends(get_current_user_from_jwt)
    ):
    skip = (page - 1) * per_page 
    patients = patient_service.get_all_patients(skip=skip,limit=per_page)
    total = patient_service.get_total_patients()
    last_page = math.ceil(total / per_page)
    return {
        "data": patients,
        "total": total,
        "page": page,
        "per_page": per_page,
        "last_page": last_page
    }

@app.post("/api/patients",status_code=201,response_model=PatientResponse)
def create_patient_api(
    patient_data:PatientCreate,
    patient_service: PatientService = Depends(get_patient_service),
    current_user: DBUser = Depends(get_current_user_from_jwt),
):
    patient = Patient(
        name=patient_data.name,
        age=patient_data.age,
        gender=patient_data.gender,
        phone=patient_data.phone,
        email=patient_data.email,
    )
    patient_info = patient_service.register_patient(patient)
    return patient_info

@app.post("/patients",status_code=201,response_model=PatientResponse)
def create_patient(
    patient_data:PatientCreate,
    patient_service: PatientService = Depends(get_patient_service),
    csrf_user: DBUser = Depends(verify_csrf_token),
):
    patient = Patient(
        name=patient_data.name,
        age=patient_data.age,
        gender=patient_data.gender,
        phone=patient_data.phone,
        email=patient_data.email,
    )
    patient_info = patient_service.register_patient(patient)
    return patient_info

@app.get("/patients/{patient_id}",response_model=PatientResponse)
def get_patient(patient_id: int,patient_service: PatientService = Depends(get_patient_service),current_user: DBUser = Depends(get_current_user)):
    patient_info = patient_service.get_patient_by_id(patient_id)
    return patient_info

@app.patch("/patients/{patient_id}",response_model=PatientResponse)
def update_patient(
    patient_id: int,
    patient_data:PatientUpdate,
    patient_service: PatientService = Depends(get_patient_service),
    csrf_user: DBUser = Depends(verify_csrf_token)
    ):
    try:
        return patient_service.update_patient(patient_id, patient_data)

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

@app.get("/patients/{patient_id}/appointments",response_model=list[AppointmentResponse])
def get_patient_appointments(patient_id: int,appointment_service:AppointmentService = Depends(get_appointment_service),current_user: DBUser = Depends(get_current_user)):
    try:
        return appointment_service.get_appointment_by_patient(patient_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(str(error))
            )

@app.post(
    "/appointments",
    status_code=status.HTTP_201_CREATED,
    response_model=AppointmentResponse
)
def create_appointment(
    appointment_data: AppointmentCreate,
    appointment_service: AppointmentService = Depends(get_appointment_service),
    csrf_user: DBUser = Depends(verify_csrf_token),
):
    try:
        return appointment_service.create_appointment(
            patient_id=appointment_data.patient_id,
            appointment_date=appointment_data.appointment_date,
            appointment_time=appointment_data.appointment_time,
            reason=appointment_data.reason,
            notes=appointment_data.notes
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
@app.get("/appointments/{appointment_id}",response_model=AppointmentResponse)
def get_appointment(appointment_id:int,appointment_service:AppointmentService=Depends(get_appointment_service),current_user: DBUser = Depends(get_current_user)):
    try:
        return appointment_service.get_appointment_by_id(appointment_id)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
@app.get("/appointments",response_model=AppointmentPaginationResponse)
def get_appointment_by_date(
    appointment_date:date,
    page:int = Query(1,ge=1),
    per_page:int = Query(10,ge=1,le=100),
    appointment_service:AppointmentService=Depends(get_appointment_service),
    current_user: DBUser = Depends(get_current_user)
):
    skip = (page - 1) * per_page
    appointments = appointment_service.get_appointments_by_date(
        appointment_date,
        skip,
        per_page
    )
    total = appointment_service.appointment_count_by_date(appointment_date)
    last_page = math.ceil(total / per_page)
    return {
        "data": appointments,
        "total": total,
        "page": page,
        "per_page": per_page,
        "last_page": last_page
    }
    

@app.patch("/appointments/{appointment_id}/reschedule",response_model=AppointmentResponse)
def appointment_reschedule(
    appointment_id:int,appointment_data:AppointmentReschedule,
    appointment_service:AppointmentService=Depends(get_appointment_service),
    csrf_user: DBUser = Depends(verify_csrf_token),
):
    try: 
        return appointment_service.reschedule_appointment(appointment_id,appointment_data.new_date,appointment_data.new_time)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )
@app.patch("/appointments/{appointment_id}/status",response_model=AppointmentResponse)
def appointments_status_update(
    appointment_id:int,appointment_data:AppointmentStatusUpdate,
    appointment_service:AppointmentService=Depends(get_appointment_service),
    csrf_user: DBUser = Depends(verify_csrf_token),
):
    try:
        return appointment_service.update_appointment_status(appointment_id,appointment_data.new_status)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

#Display the patient list in the HTML page
@app.get("/patients-page")
def patients_page(
    request: Request,
    current_user: DBUser = Depends(get_current_user),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    q: str | None = Query(None),
    patient_service: PatientService = Depends(get_patient_service)
):
    skip = (page - 1) * per_page
    patients = patient_service.get_all_patients(skip=skip, limit=per_page, term=q)
    total = patient_service.get_total_patients(term=q)
    last_page = math.ceil(total / per_page)

    return templates.TemplateResponse(
        request=request,
        name="patients.html",
        context={"patients": patients, "page": page, "per_page": per_page, "last_page": last_page}
    )

@app.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse
)
def register_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    try:
        user = User(
            name=user_data.name,
            email=user_data.email,
            password=user_data.password,
            role='Receptionist'  # Default role for registered users
        )

        return user_service.register_user(user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )
@app.post("/login")
def login(
    request:Request,
    login_data:UserLogin,
    user_service:UserService=Depends(get_user_service)
):
    user = user_service.authenticate_user(login_data.email,login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    request.session.clear()
    request.session["user_id"] = user.id
    request.session["csrf_token"] = secrets.token_urlsafe(16)
    return {
        "message":"Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        },
        "csrf_token": request.session["csrf_token"]
    }

@app.get("/dashboard")
def dashboard(
    current_user:DBUser=Depends(get_current_user)
):
    return {
        "message": f"Welcome {current_user.name}",
        "role": current_user.role
    }
@app.post("/logout")
def logout(
    request: Request,
    csrf_user: DBUser = Depends(verify_csrf_token),
    ):
    request.session.clear()

    return {
        "message": "Logout successful"
    }
@app.get("/doctor-dash")
def doctor_dashboard(
    current_user: DBUser = Depends(require_role("Doctor", get_current_user))
):
    return {"message": "Welcome Doctor"}

@app.get("/api/doctor-dash")
def doctor_dashboard(
    current_user: DBUser = Depends(require_role("Doctor",get_current_user_from_jwt))
):
    return {"message": "Welcome Doctor"}

@app.post("/login/jwt",response_model=LoginTokenResponse)
def login_with_jwt(
    login_data: UserLogin,
    user_service: UserService = Depends(get_user_service),
    refresh_token_service:RefreshTokenService = Depends(get_refresh_token_service)
):
    user = user_service.authenticate_user(login_data.email,login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    user_payload = {
        "sub":str(user.id)
    }
    access_token = create_access_token(user_payload)
    refresh_token = create_refresh_token()
    try:
        token_result = refresh_token_service.store_refresh_token(
            user.id,
            refresh_token
        )
        refresh_token_service.db.commit()
    except Exception:
        refresh_token_service.db.rollback()
        raise
    
    result = {
        "access_token":access_token,
        "refresh_token":token_result["token"],
        "token_type":"bearer"
    }
    return result

@app.post("/auth/refresh",response_model=RefreshTokenResponse)
def renew_token(
    refresh_token:RefreshTokenRequest,
    refresh_token_service:RefreshTokenService = Depends(get_refresh_token_service)
):
    new_refresh_token = refresh_token_service.rotate_refresh_token(refresh_token.refresh_token)
    if new_refresh_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Refresh Token"
        )
    user_payload = {
        "sub":str(new_refresh_token["user_id"])
    }
    access_token = create_access_token(user_payload)

    return {
        "refresh_token":new_refresh_token["token"],
        "access_token":access_token,
        "token_type":"bearer"
    }

@app.post(
    "/api/rag/ask",
    response_model=RAGAnswerResponse
)
def ask_clinic_knowledge(
    request_data: RAGQuestionRequest,
    current_user: DBUser = Depends(get_current_user_from_jwt)
):
    return answer_question(
        settings.RAG_COLLECTION_NAME,
        question=request_data.question,
        clinic_id=settings.RAG_CLINIC_ID
    )