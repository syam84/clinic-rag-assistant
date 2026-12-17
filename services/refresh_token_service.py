from models.db_refresh_token import DBRefreshToken
from core.security import hash_refresh_token
from sqlalchemy.orm import Session
from datetime import datetime,timedelta,timezone
from sqlalchemy import select,update
from core.security import create_refresh_token

class RefreshTokenService:
    def __init__(self, db: Session):
            self.db = db
    def store_refresh_token(self,user_id:int , token:str):
        hashed_token = hash_refresh_token(token)
        now = datetime.now(timezone.utc)
        expires_at = now+timedelta(days=7)
        db_refresh_token = DBRefreshToken(
                user_id = user_id,
                token_hash = hashed_token,
                expires_at = expires_at,
                created_at = now
        )
        self.db.add(db_refresh_token)

        self.db.flush()
        
        result = {
            "id": db_refresh_token.id,
            "token" : token,
            "user_id": db_refresh_token.user_id,
            "expires_at": db_refresh_token.expires_at,
            "created_at": db_refresh_token.created_at,
        }


        return result

    def get_valid_refresh_token(self, token: str):
        hashed_token = hash_refresh_token(token)
        now = datetime.now(timezone.utc)
        statement = select(DBRefreshToken).where(
            DBRefreshToken.token_hash == hashed_token,
            DBRefreshToken.revoked_at.is_(None)
            )
        refresh_token = self.db.scalar(statement)
        
        if refresh_token is None:
            return None
        
        expires_at = refresh_token.expires_at
        if expires_at is None:
            return None

        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)

        if expires_at <= now:
            return None

        return refresh_token
    
    def revoke_refresh_token(self, token: str):
        hashed_token = hash_refresh_token(token)
        now = datetime.now(timezone.utc)
        update_result = update(DBRefreshToken).where(
            DBRefreshToken.token_hash == hashed_token,
            DBRefreshToken.revoked_at.is_(None)
        ).values(
            revoked_at = now
        )
        result = self.db.execute(update_result)
        return result.rowcount == 1

    def rotate_refresh_token(self,old_token: str):
        try:
            valid_token = self.get_valid_refresh_token(old_token)
            if valid_token is None:
                return None
            user_id = valid_token.user_id
            if not self.revoke_refresh_token(old_token):
                raise ValueError("Unable to revoke refresh token")
            new_token = create_refresh_token()
            result = self.store_refresh_token(user_id,new_token)
            self.db.commit()
            return result
        except Exception:
            self.db.rollback()
            raise

