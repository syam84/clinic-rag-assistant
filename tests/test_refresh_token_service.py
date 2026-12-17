from core.security import hash_refresh_token
#from fastapi.testclient import TestClient
from datetime import datetime,timedelta,timezone
from models.db_refresh_token import DBRefreshToken
from sqlalchemy import select
#from api.main import app
import secrets
#client = TestClient(app)

def test_store_refresh_token(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)

    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token

    db_token = refresh_token_service.db.query(DBRefreshToken).filter_by(
        user_id=registered_user_info["id"]
    ).first()
    assert db_token.token_hash != raw_refresh_token
    assert db_token.token_hash == hash_refresh_token(raw_refresh_token)

def test_get_valid_refresh_token(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)

    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token

    retrieved_token = refresh_token_service.get_valid_refresh_token(raw_refresh_token)
    assert retrieved_token is not None
    assert retrieved_token.user_id == registered_user_info["id"]

def test_unknown_token_return_none(refresh_token_service):
    raw_refresh_token = secrets.token_urlsafe(64)
    retrieved_token = refresh_token_service.get_valid_refresh_token(raw_refresh_token)
    assert retrieved_token is None

def test_expired_token_return_none(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)

    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token

    now = datetime.now(timezone.utc)
    expires_at = now-timedelta(hours=1)
    db_token = refresh_token_service.db.scalar(
        select(DBRefreshToken).where(
            DBRefreshToken.token_hash == hash_refresh_token(raw_refresh_token)
        )
    )
    db_token.expires_at = expires_at
    refresh_token_service.db.commit()

    retrieved_token = refresh_token_service.get_valid_refresh_token(raw_refresh_token)
    assert retrieved_token is None

def test_revoked_token_return_none(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)

    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token
    assert refresh_token_service.revoke_refresh_token(raw_refresh_token) is True
    

    retrieved_token = refresh_token_service.get_valid_refresh_token(raw_refresh_token)
    assert retrieved_token is None

def test_revoked_token_multiple_call(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)

    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token
    assert refresh_token_service.revoke_refresh_token(raw_refresh_token) is True
    assert refresh_token_service.revoke_refresh_token(raw_refresh_token) is False

def test_rotate_refresh_token(user,user_service,refresh_token_service):
    registered_user_info = user_service.register_user(user)
    raw_refresh_token = secrets.token_urlsafe(64)
    stored_response = refresh_token_service.store_refresh_token(registered_user_info["id"],raw_refresh_token)
    assert stored_response is not None
    assert stored_response["user_id"] == registered_user_info["id"]
    assert stored_response['token'] == raw_refresh_token

    new_token = refresh_token_service.rotate_refresh_token(raw_refresh_token)
    assert new_token["token"] != raw_refresh_token

    old_token_validity = refresh_token_service.get_valid_refresh_token(raw_refresh_token)
    assert old_token_validity is None

    new_token_validity = refresh_token_service.get_valid_refresh_token(new_token["token"])
    assert new_token_validity.token_hash == hash_refresh_token(new_token["token"])
    assert new_token_validity.user_id == registered_user_info["id"]

