from sqlalchemy import text

from app.database.connection import engine,Base
from app.database import models


try:

#Reads the SQLAlchemy models registered with Base.
#Checks which tables are missing.
#Creates those tables in PostgreSQL
    Base.metadata.create_all(bind = engine)

    with engine.connect() as connection:
        result = connection.execute(text("SELECT version()"))
        print("Database connected successfully")
        print("Ticket table created successfully")
        print(result.scalar())

except Exception as e:
    print("Database error:", e)