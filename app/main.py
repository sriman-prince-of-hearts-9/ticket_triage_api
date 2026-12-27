#main.py -> Receives requests and validates input
from fastapi import FastAPI, status, HTTPException, Depends
from app.schemas.ticket import TicketResponse
from pydantic import BaseModel, Field
from app.api.dependencies import pagination_params
from app.services.ticket_service import TicketService
from sqlalchemy.orm import Session
from app.database.dependencies import get_db

def get_ticket_service(db: Session = Depends(get_db)):
    return TicketService(db)

app = FastAPI(
    title = "Support Ticket Triage API",
    description = "API for managing support tickets",
    version = "1.0.0"
)

#Request Schema(pydantic_model)/Defines structure of incoming data
class TicketCreate(BaseModel):
    title: str = Field(min_length = 3)
    description: str
    priority: str = "Medium"

class TicketUpdate(BaseModel):
    title: str = Field(min_length = 3)
    description: str
    priority: str
    status: str

class TicketPatch(BaseModel):
    title: str | None = Field(default=None, min_length=3)
    description: str | None = None
    priority: str | None = None
    status: str | None =  None



#Home endpoint
@app.get("/")
def home():
    return {"msg": "Support Ticket Triage API is running!"}


#Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }

#Get : Retrive all tickets

@app.get("/tickets")
def get_tickets(
    status: str | None = None,
    priority: str | None = None,
    pagination: dict = Depends(pagination_params),
     ticket_service: TicketService = Depends(get_ticket_service)
):
    filtered_tickets = ticket_service.get_all_tickets()

    if status: 
        filtered_tickets = [
            ticket for ticket in filtered_tickets
            if ticket.status == status
        ]

    if priority:
        filtered_tickets = [
            ticket for ticket in filtered_tickets
            if ticket.priority == priority
        ]

    skip = pagination["skip"]
    limit = pagination["limit"]
    
    return {
        "tickets": filtered_tickets[skip:skip + limit]
    }

@app.get("/tickets/{ticket_id}",
         response_model = TicketResponse
         )
def get_ticket(ticket_id: int,
               ticket_service: TicketService = Depends(get_ticket_service)):
    ticket = ticket_service.get_ticket_by_id(ticket_id)

    if ticket is None:

        raise HTTPException(
            status_code = 404,
            detail = "Ticket not found"
        )
    return ticket

#POST : Create a ticket(request_body)
@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: TicketCreate,ticket_service: 
                  TicketService = Depends(get_ticket_service)):

    return ticket_service.create_ticket(
        title= ticket.title,
        description = ticket.description,
        priority = ticket.priority
    )

@app.put("/tickets/{ticket_id}")
def update_ticket(ticket_id: int, update_ticket: TicketUpdate,
                  ticket_service: TicketService = Depends(get_ticket_service)):

    updated_data = update_ticket.model_dump()

    ticket = ticket_service.update_ticket(ticket_id, updated_data)

    if ticket is None:
        raise HTTPException(status_code=404,
                            detail = "Ticket not found")
    return ticket

@app.patch("/tickets/{ticket_id}")
def patch_ticket(ticket_id: int, updates: TicketPatch,
                 ticket_service: TicketService = Depends(get_ticket_service)):

    update_data = updates.model_dump(exclude_unset = True)

    ticket = ticket_service.patch_ticket(ticket_id, update_data)

    if ticket is None:

        raise HTTPException(
            status_code=404,detail = "Ticket not found"
        )
    return ticket

@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(ticket_id: int,
                  ticket_service: TicketService = Depends(get_ticket_service)):

    deleted = ticket_service.delete_ticket(ticket_id)

    if not deleted:

        raise HTTPException(
            status_code = 404,
            detail = "Ticket not found"
        )

    return None
