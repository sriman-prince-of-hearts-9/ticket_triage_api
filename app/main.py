from fastapi import FastAPI, status, HTTPException
from app.schemas.ticket import TicketResponse
from pydantic import BaseModel, Field


app = FastAPI(
    title = "Support Ticket Triage API",
    description = "API for managing support tickets",
    version = "1.0.0"
)

#Temporary storage
tickets = []

next_ticket_id = 1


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
# GET: Retrieve all tickets
@app.get("/tickets")
def get_tickets(
    status: str | None = None,
    priority: str | None = None,
    skip: int = 0,
    limit: int = 10
):
    filtered_tickets = tickets

    if status: 
        filtered_tickets = [
            ticket for ticket in filtered_tickets
            if ticket[status] == status
        ]

    if priority:
        filtered_tickets = [
            ticket for ticket in filtered_tickets
            if ticket["priority"] == priority
        ]
    return {
        "tickets": filtered_tickets[skip:skip + limit]
    }

@app.get("/tickets/{ticket_id}",
         response_model = TicketResponse
         )
def get_ticket(ticket_id: int):
    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket

    raise HTTPException(
        status_code = 404,
        detail = "Ticket not found"
    )

#POST : Create a ticket(request_body)
@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: TicketCreate):

    global next_ticket_id

    new_ticket = {
        "id": next_ticket_id,
        "title": ticket.title,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": "Open"
    }

    tickets.append(new_ticket)#Saving the ticket
    next_ticket_id +=1
    return new_ticket

@app.put("/tickets/{ticket_id}")
def update_ticket(ticket_id: int, update_ticket: TicketUpdate):

    for ticket in tickets:
        if ticket["id"] == ticket_id:

            ticket["title"]= update_ticket.title
            ticket["description"]= update_ticket.description
            ticket["priority"]= update_ticket.priority
            ticket["status"]= update_ticket.status

            return ticket
    raise HTTPException(status_code=404,
                        detail = "Ticket not found")

@app.patch("/tickets/{ticket_id}")
def patch_ticket(ticket_id: int, updates: TicketPatch):

    for ticket in tickets:
        if ticket["id"] == ticket_id:
            update_data = updates.model_dump(exclude_unset= True)

            ticket.update(update_data)

            return ticket

    raise HTTPException(
        status_code=404,detail = "Ticket not found"
    )

@app.delete("/tickets/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int):

    for index, ticket in enumerate(tickets):

        if ticket["id"] == ticket_id:

            tickets.pop(index)

            return

    raise HTTPException(
        status_code = 404,
        detail = "Ticket not found"
    )