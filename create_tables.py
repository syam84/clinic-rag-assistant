from database.connection import engine
from database.base import Base

# Import models so SQLAlchemy registers their table definitions
from models.db_patient import DBPatient

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")