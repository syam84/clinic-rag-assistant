
import pytest

from sqlalchemy import event
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.base import Base
from models.db_patient import DBPatient
from models.patient import Patient
from services.patient_service import PatientService
from models.db_appointment import DBAppointment
from services.appointment_service import AppointmentService
from models.db_user import DBUser
from models.user import User
from services.user_service import UserService
from api.main import app
from fastapi.testclient import TestClient
from database.dependencies import get_db
from services.refresh_token_service import RefreshTokenService

@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()

@pytest.fixture
def test_session_factory(test_engine):
    return sessionmaker(bind=test_engine)


@pytest.fixture
def patient():
    return Patient(
        "Rahul",
        35,
        "Male",
        "9876543210"
    )

@pytest.fixture
def patient_service(test_session_factory):
    db = test_session_factory()
    service = PatientService(db)

    yield service

    db.close()
    
@pytest.fixture
def appointment_service(test_session_factory):
     db = test_session_factory()
     service = AppointmentService(db)

     yield service
     db.close()
@pytest.fixture
def refresh_token_service(test_session_factory):
    db = test_session_factory()
    try:
        yield RefreshTokenService(db)
    finally:
        db.close()

@pytest.fixture
def user():
    return User(
        name="John",
        email="john@example.com",
        password="mypassword123",
        role="Receptionist"
    )
@pytest.fixture
def user_service(test_session_factory):
     db = test_session_factory()
     service = UserService(db)

     yield service
     db.close()

@pytest.fixture
def authenticated_client(test_session_factory,user,override_dependencies):
    db = test_session_factory()
    try:
        user_service = UserService(db)
        user_service.register_user(user)
        with TestClient(app) as client:
            login_response =  client.post("/login", json={
                    "email": "john@example.com",
                    "password": "mypassword123"
                })
            assert login_response.status_code == 200
            csrf_token = login_response.json()["csrf_token"]
            yield client, {"X-CSRF-Token": csrf_token}
    finally:
        db.close()
@pytest.fixture(autouse=True)
def override_dependencies(test_session_factory):
    def override_get_db():
        db = test_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    yield

    app.dependency_overrides.clear()