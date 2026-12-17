from core.security import hash_password,hash_refresh_token
from fastapi.testclient import TestClient
from datetime import datetime,timedelta,timezone
from sqlalchemy import select

from models.db_user import DBUser
from models.db_refresh_token import DBRefreshToken
from api.main import app
client = TestClient(app)

def test_active_user_with_jwt(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    patients_response = client.get("/api/patients",headers={
        "Authorization":f"Bearer {access_token}"
    })
    assert patients_response.status_code == 200
    assert "data" in patients_response.json()
    assert "total" in patients_response.json()

def test_patients_without_jwt_returns_401():
    patients_response = client.get("/api/patients")
    assert patients_response.status_code == 401
    assert patients_response.json()['detail'] == "Not authenticated"

def test_expired_jwt_returns_401():
    patients_response = client.get("/api/patients",headers={
        "Authorization": f"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwiZXhwIjoxNzk2NzIwOTEyfQ.wiRmbMQgZsqeWnl2exhwrcJlCUkDTDx4-YHHShzxlEE"
    })
    assert patients_response.status_code == 401
    assert patients_response.json()['detail'] == "Token has expired"

def test_modified_jwt_returns_401():
    patients_response = client.get("/api/patients",headers={
            "Authorization": f"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwiZXhwIjoxNzk2NzIwOTEyfQ.wiRmbMQgZsqeWnl2exhwrcJlCUkDTDx4-YHHShzxlWWs"
        })
    assert patients_response.status_code == 401
    assert patients_response.json()['detail'] == "Invalid authentication credentials"

def test_inactive_user_with_jwt_returns_401(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    db_user = user_service.db.query(DBUser).filter_by(
        email=user.email
    ).first()

    db_user.is_active = False
    user_service.db.commit()

    patients_response = client.get("/api/patients",headers={
        "Authorization":f"Bearer {access_token}"
    })
    assert patients_response.status_code == 401
    assert patients_response.json()['detail'] == "Not authenticated"

def test_doctor_dash_board_successfull_access(user_service,test_session_factory):
    user = DBUser(
        name="syam",
        email="syam84@example.com",
        password=hash_password("mypassword123"),
        role="Doctor",
        is_active=True
    )

    user_service.db.add(user)
    user_service.db.commit()
    user_service.db.refresh(user)
    user_service.db.close()

   
    login_response = client.post("/login/jwt",json={
            "email":"syam84@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    patients_response = client.get("/api/doctor-dash",headers={
        "Authorization":f"Bearer {access_token}"
    })
    assert patients_response.status_code == 200
    assert patients_response.json()['message'] == "Welcome Doctor"

def test_doctor_dash_board_with_no_permission(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    patients_response = client.get("/api/doctor-dash",headers={
        "Authorization":f"Bearer {access_token}"
    })
    assert patients_response.status_code == 403

def test_session_end_point_with_valid_session(authenticated_client):
    client,csrf_headers = authenticated_client
    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/patients",json=payload,headers=csrf_headers)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "Vihaan"
    assert data["age"] == 6
    assert data["gender"] == "Male"
    assert data["phone"] == "8861592626"
    assert data["email"] == "vihaan@test.com"

def test_session_end_point_without_csrf(authenticated_client):
    client,csrf_headers = authenticated_client
    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/patients",json=payload)

    assert response.status_code == 403

    data = response.json()

    assert data["detail"] == "You do not have permission to access this resource"

def test_patient_creation_with_valid_jwt(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/api/patients",json=payload,headers={
        "Authorization":f"Bearer {access_token}"
    })

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "Vihaan"
    assert data["age"] == 6
    assert data["gender"] == "Male"
    assert data["phone"] == "8861592626"
    assert data["email"] == "vihaan@test.com"
def test_patient_creation_without_jwt(user,user_service):
    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/api/patients",json=payload)

    assert response.status_code == 401

def test_patient_creation_with_invalid_jwt(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]

    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/api/patients",json=payload,headers={
        "Authorization":f"Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwiZXhwIjoxNzk2NzIwOTEyfQ.wiRmbMQgZsqeWnl2exhwrcJlCUkDTDx4-YHHShzxlWWs"
    })

    assert response.status_code == 401

def test_refresh_token_rotation_flow_success(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["refresh_token"] is not None
    assert login_response.json()["token_type"] == "bearer"

    access_token = login_response.json()["access_token"]
    refresh_token = login_response.json()["refresh_token"]
   
    payload ={
            'name':'Vihaan',
            'age':6,
            'gender':'Male',
            'phone':'8861592626',
            'email':'vihaan@test.com'
        }
    response = client.post("/api/patients",json=payload,headers={
        "Authorization":f"Bearer {access_token}"
    })

    assert response.status_code == 201

    rotate_token = client.post("/auth/refresh",json={"refresh_token":refresh_token})
    assert rotate_token.status_code == 200

def test_invalid_refresh_token_rotation_flow():
    rotate_token = client.post("/auth/refresh",json={"refresh_token":"huqO78sDhGtGirdQxBA21F9e1PJZhKQfJJ4yy4nlrRSD7QPxAc1sAqUehQ4RvaJ2a8x3zvMlV-3hSBu99Q_4Gg"})
    assert rotate_token.status_code == 401

def test_refresh_token_reusing_flow(user,user_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["refresh_token"] is not None
    assert login_response.json()["token_type"] == "bearer"

    access_token = login_response.json()["access_token"]
    refresh_token = login_response.json()["refresh_token"]
   
    payload ={
            'name':'Vihaan',
            'age':6,
            'gender':'Male',
            'phone':'8861592626',
            'email':'vihaan@test.com'
        }
    response = client.post("/api/patients",json=payload,headers={
        "Authorization":f"Bearer {access_token}"
    })

    assert response.status_code == 201

    rotate_token = client.post("/auth/refresh",json={"refresh_token":refresh_token})
    assert rotate_token.status_code == 200
    assert rotate_token.json()["access_token"] != access_token
    assert rotate_token.json()["refresh_token"] != refresh_token

    rotate_token = client.post("/auth/refresh",json={"refresh_token":refresh_token})
    assert rotate_token.status_code == 401

def test_refresh_token_expired_flow(user,user_service,refresh_token_service):
    user_service.register_user(user)
    login_response = client.post("/login/jwt",json={
            "email":"john@example.com",
            "password":"mypassword123"
        })

    assert login_response.status_code == 200
    assert login_response.json()["access_token"] is not None
    assert login_response.json()["refresh_token"] is not None
    assert login_response.json()["token_type"] == "bearer"

    refresh_token = login_response.json()["refresh_token"]

    now = datetime.now(timezone.utc)
    expired_at = now-timedelta(days=1)
    db_token = refresh_token_service.db.scalar(
        select(DBRefreshToken).where(
            DBRefreshToken.token_hash == hash_refresh_token(refresh_token)
        )
    )
    db_token.expires_at = expired_at
    refresh_token_service.db.commit()
   

    rotate_token = client.post("/auth/refresh",json={"refresh_token":refresh_token})
    assert rotate_token.status_code == 401
    