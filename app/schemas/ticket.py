
# app/schemas/ticket.py

from typing import Literal
from pydantic import BaseModel, Field


class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5)
    priority: Literal["Low", "Medium", "High"] = "Medium"


class TicketUpdate(BaseModel):
    title: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=5)
    priority: Literal["Low", "Medium", "High"]
    status: str = Field(min_length=1)


class TicketPatch(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, min_length=5)
    priority: Literal["Low", "Medium", "High"] | None = None
    status: str | None = Field(default=None, min_length=1)


class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str

    model_config = {
        "from_attributes": True
    }


class TicketListResponse(BaseModel):
    tickets: list[TicketResponse]
