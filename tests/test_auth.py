import pytest
from core.security import hash_password
from database.dependencies import get_db

from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient

from api.auth import get_current_user
from models.db_user import DBUser
from starlette.middleware.sessions import SessionMiddleware
from api.main import app
import jwt


app_test = FastAPI()
app_test.add_middleware(
    SessionMiddleware,
    secret_key="test-secret-key",
    max_age=3600,
    same_site="lax",
    https_only=False
)
@app_test.post("/test-login/{user_id}")
def create_test_session(user_id: int, request: Request):
    request.session["user_id"] = user_id
    return {"message": "Session created"}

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

@app_test.get("/protected")
def protected_route(
    current_user: DBUser = Depends(get_current_user)
):
    return {
        "message": "Welcome",
        "user": current_user.name
    }
def test_access_without_login():
    client = TestClient(app_test)

    response = client.get("/protected")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

def test_access_with_valid_session(test_session_factory):
    db = test_session_factory()

    user = DBUser(
        name="John",
        email="john@example.com",
        password="hashed_password",
        role="Receptionist",
        is_active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    user_id = user.id
    db.close()

    client = TestClient(app_test)

    client.post(f"/test-login/{user_id}")

    response = client.get("/protected")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome"
    assert response.json()["user"] == "John"
def test_patient_access_without_login():
    client = TestClient(app)

    response = client.get("/patients-page")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
def test_patient_access_after_login():
    client = TestClient(app)

    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200

    response = client.get("/patients-page")

    assert response.status_code == 200
def test_logout_successfully():
    client = TestClient(app)

    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200

    logout_response = client.post("/logout",headers={"X-CSRF-Token":login_response.json()["csrf_token"]})

    assert logout_response.status_code == 200
def test_access_after_logout():
    client = TestClient(app)

    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200

    response = client.get("/patients-page",headers={"X-CSRF-Token":login_response.json()["csrf_token"]})

    assert response.status_code == 200

    logout_response = client.post("/logout",headers={"X-CSRF-Token":login_response.json()["csrf_token"]})

    assert logout_response.status_code == 200

    response = client.get("/patients-page")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

def test_permission_check_success(test_session_factory):
    db = test_session_factory()
   
    user = DBUser(
        name="John",
        email="john@example.com",
        password=hash_password("mypassword123"),
        role="Doctor",
        is_active=True
    )

    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()

    client = TestClient(app)

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200

    response = client.get("/doctor-dash")

    assert response.status_code == 200
def test_forbidden_status():
    client = TestClient(app)
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200
    response = client.get("/doctor-dash")

    assert response.status_code == 403
def test_unauthenticated():
    client = TestClient(app)

    response = client.get("/doctor-dash")

    assert response.status_code == 401

def test_csrf_validation_success():
    client = TestClient(app)
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200
    response_data = login_response.json()
    csrf_token = response_data["csrf_token"]
    assert csrf_token is not None

    payload ={
            'name':'Vihaan',
            'age':6,
            'gender':'Male',
            'phone':'8861592626',
            'email':'vihaan@test.com'
    }

    response = client.post(
        "/patients",
        json=payload,
        headers={"X-CSRF-Token": csrf_token},
    )

    assert response.status_code == 201
    response = client.get("/patients")
                    
    assert response.status_code == 200
    patients_data = response.json()
    assert patients_data['total'] == 1
def test_csrf_missing_validation():
    client = TestClient(app)
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200
    response_data = login_response.json()
    csrf_token = response_data["csrf_token"]
    assert csrf_token is not None

    payload ={
        'name':'Sidharth',
        'age':13,
        'gender':'Male',
        'phone':'8861592626',
        'email':'sidhu@test.com'
    }

    response = client.post(
        "/patients",
        json=payload
    )

    assert response.status_code == 403

    response = client.get("/patients")
                        
    assert response.status_code == 200
    patients_data = response.json()
    assert patients_data['total'] == 0
    
def test_invalid_csrf():
    client = TestClient(app)
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    login_response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert login_response.status_code == 200
    response_data = login_response.json()
    csrf_token = response_data["csrf_token"]
    assert csrf_token is not None
    payload ={
            'name':'Vihaan123',
            'age':6,
            'gender':'Male',
            'phone':'8861592626',
            'email':'vihaan123@test.com'
    }
    response = client.post(
        "/patients",
        json=payload,
        headers={"X-CSRF-Token": "qwer1234zxcv5678"},
    )

    assert response.status_code == 403

    response = client.get("/patients")
                        
    assert response.status_code == 200
    patients_data = response.json()
    assert patients_data['total'] == 0
    
def test_unauthenticated_post_expect_401():
    client = TestClient(app)
    payload ={
            'name':'Vihaan123',
            'age':6,
            'gender':'Male',
            'phone':'8861592626',
            'email':'vihaan123@test.com'
    }
    response = client.post(
        "/patients",
        json=payload,
        headers={"X-CSRF-Token": "qwer1234zxcv5678"},
    )

    assert response.status_code == 401

def test_authenticated_client(authenticated_client):
    client, csrf_headers = authenticated_client

    response = client.get("/patients")

    assert response.status_code == 200