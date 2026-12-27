#schemas/ticket.py---SQLAlchemy Model -> Request and Response Validation
from typing import Literal
from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5)
    priority: Literal["Low", "Medium", "High"] = "Medium"


class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str

    model_config = {
        "from_attributes": True
    }
