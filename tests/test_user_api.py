import pytest
from fastapi.testclient import TestClient

from api.main import app
from database.dependencies import get_db
from models.db_user import DBUser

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

client = TestClient(app)

def test_register_user_api():
    response = client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "John"
    assert data["email"] == "john@example.com"
    assert data["role"] == "Receptionist"
    assert data["is_active"] is True
    assert "password" not in data
def test_register_user_api_with_duplicate_email():
    # First, register a user
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    # Then, try to register another user with the same email
    response = client.post("/register", json={
        "name": "Jane",
        "email": "john@example.com",
        "password": "anotherpassword123"
    })

    assert response.status_code == 409
    assert response.json()["detail"] == "User with this email already exists!"
def test_register_user_api_with_invalid_data():
    #Invalid name (too short)
    response = client.post("/register", json={
        "name": "q",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert response.status_code == 422  # Unprocessable Entity due to validation errors 
    #Invalid email format
    response = client.post("/register", json={
        "name": "John",
        "email": "invalid-email-format",
        "password": "mypassword123"
    })

    assert response.status_code == 422
    #Invalid password (too short)
    response = client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": ""
    })

    assert response.status_code == 422
def test_authenticate_user_successfully(user_service, user):
    user_service.register_user(user)

    authenticated_user = user_service.authenticate_user(
        user.email,
        user.password
    )

    assert authenticated_user is not None
    assert authenticated_user.email == user.email
    assert authenticated_user.role == "Receptionist"


def test_authenticate_user_with_wrong_password(user_service, user):
    user_service.register_user(user)

    authenticated_user = user_service.authenticate_user(
        user.email,
        "wrongpassword"
    )

    assert authenticated_user is None


def test_authenticate_user_with_non_existing_email(user_service):
    authenticated_user = user_service.authenticate_user(
        "unknown@example.com",
        "mypassword123"
    )

    assert authenticated_user is None


def test_authenticate_inactive_user(user_service, user):
    user_service.register_user(user)

    db_user = user_service.db.query(DBUser).filter_by(
        email=user.email
    ).first()

    db_user.is_active = False
    user_service.db.commit()

    authenticated_user = user_service.authenticate_user(
        user.email,
        user.password
    )

    assert authenticated_user is None
def test_login_api_successfully():
    # First, register a user
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    # Then, try to login with the registered user
    response = client.post("/login", json={
        "email": "john@example.com",
        "password": "mypassword123"
    })

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
def test_login_with_wrong_password():
    # First, register a user
    client.post("/register", json={
        "name": "John",
        "email": "john@example.com",
        "password": "mypassword123"
    })

    # Then, try to login with the registered user
    response = client.post("/login", json={
        "email": "john@example.com",
        "password": "wrongpassword"
    })

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
def test_login_with_non_existing_user():
    response = client.post("/login", json={
        "email": "unknown@example.com",
        "password": "mypassword123"
    })

    assert response.status_code == 401