#Contains business logic and database operations
from app.database.models import Ticket
class TicketService:
    def __init__(self,db):
        self.db = db#db:database session passed into the constructor.

    def create_ticket(self, title, description, priority):

        new_ticket = Ticket(
            title=title,
            description=description,
            priority=priority,
            status="Open"
        )

        self.db.add(new_ticket)#Adds the new ticket to the session
        self.db.commit()#Saves the transaction to PostgreSQL
        self.db.refresh(new_ticket)#Retrieves updated database values, including the generated ID

        return new_ticket

        
    def get_all_tickets(self, status=None, priority=None, skip=0, limit=10):

        query = self.db.query(Ticket)

        if status:
            query = query.filter(Ticket.status == status)

        if priority:
            query = query.filter(Ticket.priority == priority)

        return query.offset(skip).limit(limit).all()


    def get_ticket_by_id(self, ticket_id):
        return self.db.query(Ticket).filter(
            Ticket.id == ticket_id
        ).first()

    def update_ticket(self, ticket_id, updated_data):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return None

        for key, value in updated_data.items():
            setattr(ticket, key, value)

        self.db.commit()
        self.db.refresh(ticket)

        return ticket

    def patch_ticket(self, ticket_id, updates):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return None

        for key, value in updates.items():
            setattr(ticket, key, value)

        self.db.commit()
        self.db.refresh(ticket)

        return ticket

    def delete_ticket(self, ticket_id):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return False

        self.db.delete(ticket)
        self.db.commit()

        return True