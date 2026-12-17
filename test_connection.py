from database.connection import engine
from sqlalchemy import text

with engine.connect() as connection:
    result = connection.execute(text("SELECT 1 + 1"))
    print("Result:", result.scalar())

    result = connection.execute(text("SELECT 'Clinic Management'"))
    print("Application:", result.scalar())