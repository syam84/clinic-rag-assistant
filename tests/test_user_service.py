import pytest
from services.user_service import UserService
from core.security import verify_password
from models.db_user import DBUser

def test_register_user(user_service, user):
    result = user_service.register_user(user)

    assert result["id"] is not None
    assert result["name"] == "John"
    assert result["email"] == "john@example.com"
    assert result["role"] == "Receptionist"
    assert result["is_active"] is True
    assert "password" not in result

    db_user = user_service.db.get(DBUser, result["id"])
    assert db_user.password != user.password
    assert verify_password(user.password, db_user.password)
def test_register_user_with_duplicate_email(user_service, user):
    user_service.register_user(user)

    with pytest.raises(ValueError, match="already exists"):
        user_service.register_user(user)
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