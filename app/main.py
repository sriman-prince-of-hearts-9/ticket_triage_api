
# main.py
# Receives HTTP requests, validates input,
# calls TicketService and returns API responses.

from fastapi import FastAPI, status, HTTPException, Depends
from sqlalchemy.orm import Session

# Import request and response schemas
from app.schemas.ticket import (
    TicketCreate,
    TicketUpdate,
    TicketPatch,
    TicketResponse,
    TicketListResponse
)

# Import reusable dependencies
from app.api.dependencies import pagination_params
from app.database.dependencies import get_db

# Import service layer
from app.services.ticket_service import TicketService


# Dependency: Creates TicketService with a database session
def get_ticket_service(db: Session = Depends(get_db)):
    return TicketService(db)


# FastAPI application
app = FastAPI(
    title="Support Ticket Triage API",
    description="API for managing support tickets",
    version="1.0.0"
)


# Home endpoint
@app.get("/")
def home():
    return {
        "msg": "Support Ticket Triage API is running!"
    }


# Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# GET: Retrieve all tickets with filtering and pagination
@app.get("/tickets", response_model=TicketListResponse)
def get_tickets(
    status: str | None = None,
    priority: str | None = None,
    pagination: dict = Depends(pagination_params),
    ticket_service: TicketService = Depends(get_ticket_service)
):
    tickets = ticket_service.get_all_tickets(
        status=status,
        priority=priority,
        skip=pagination["skip"],
        limit=pagination["limit"]
    )

    return {
        "tickets": tickets
    }


# GET: Retrieve a ticket by ID
@app.get(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def get_ticket(
    ticket_id: int,
    ticket_service: TicketService = Depends(get_ticket_service)
):
    ticket = ticket_service.get_ticket_by_id(ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# POST: Create a new ticket
@app.post(
    "/tickets",
    status_code=status.HTTP_201_CREATED,
    response_model=TicketResponse
)
def create_ticket(
    ticket: TicketCreate,
    ticket_service: TicketService = Depends(get_ticket_service)
):
    return ticket_service.create_ticket(
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority
    )


# PUT: Replace all editable ticket fields
@app.put(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def update_ticket(
    ticket_id: int,
    updates: TicketUpdate,
    ticket_service: TicketService = Depends(get_ticket_service)
):
    updated_data = updates.model_dump()

    ticket = ticket_service.update_ticket(
        ticket_id,
        updated_data
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# PATCH: Update only the supplied ticket fields
@app.patch(
    "/tickets/{ticket_id}",
    response_model=TicketResponse
)
def patch_ticket(
    ticket_id: int,
    updates: TicketPatch,
    ticket_service: TicketService = Depends(get_ticket_service)
):
    update_data = updates.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    ticket = ticket_service.patch_ticket(
        ticket_id,
        update_data
    )

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return ticket


# DELETE: Delete a ticket by ID
@app.delete(
    "/tickets/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_ticket(
    ticket_id: int,
    ticket_service: TicketService = Depends(get_ticket_service)
):
    deleted = ticket_service.delete_ticket(ticket_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )

    return None
