#dependencies.py -> Provides database session and TicketService(Database session Lifecycle)
from app.database.connection import SessionLocal


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
        