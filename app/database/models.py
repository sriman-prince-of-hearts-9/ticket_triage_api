#SQLAlchemy ORM
 
from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str]= mapped_column(
        Text,
        nullable=False
    )

    priority: Mapped[str]= mapped_column(
        String(20),
        default = "Medium"
    )

    status: Mapped[str]= mapped_column(
        String(20),
        default = "Open"
    )