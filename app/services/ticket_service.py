class TicketService:
    def __init__(self):
        self.tickets = []
        self.next_ticket_id = 1

    def create_ticket(self, title, description, priority):

        new_ticket = {
            "id": self.next_ticket_id,
            "title": title,
            "description": description,
            "priority": priority,
            "status": "Open"
        }

        self.tickets.append(new_ticket)
        self.next_ticket_id += 1

        return new_ticket

    def get_all_tickets(self):
        return self.tickets

    def get_ticket_by_id(self, ticket_id):
        for ticket in self.tickets:
            if ticket["id"] == ticket_id:
                return ticket

        return None

    def update_ticket(self, ticket_id, updated_data):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return None

        ticket.update(updated_data)
        return ticket

    def patch_ticket(self, ticket_id, updates):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return None

        ticket.update(updates)
        return ticket

    def delete_ticket(self, ticket_id):
        ticket = self.get_ticket_by_id(ticket_id)

        if ticket is None:
            return False

        self.tickets.remove(ticket)
        return True