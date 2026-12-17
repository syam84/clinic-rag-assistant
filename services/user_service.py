from sqlalchemy import select
from sqlalchemy.orm import Session
from core.security import hash_password,verify_password
from models.db_user import DBUser
class UserService:
    def __init__(self, db: Session):
        self.db = db

    def register_user(self, user):
        try:
            statement = select(DBUser).where(DBUser.email == user.email)
            existing_user = self.db.scalar(statement)
            if existing_user:
                raise ValueError("User with this email already exists!")
            hashed_password = hash_password(user.password)
            db_user = DBUser(
                name=user.name,
                email=user.email,
                password=hashed_password,
                role=user.role
            )
            self.db.add(db_user)
            self.db.flush()
            result = {
                "id": db_user.id,
                "name": db_user.name,
                "email": db_user.email,
                "role": db_user.role,
                "is_active": db_user.is_active,
            }
            self.db.commit()
            return result
        except Exception:
            self.db.rollback()
            raise
    
    def authenticate_user(self, email: str, password: str):
        statement = select(DBUser).where(
            DBUser.email == email,
            DBUser.is_active == True
        )

        user = self.db.scalar(statement)

        if not user:
            return None

        if not verify_password(password, user.password):
            return None

        return user
    
   