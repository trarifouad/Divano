"""
Client Repository - Data Access Layer
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from database.models import Client


class ClientRepository:
    """Handle all database operations for clients"""

    def __init__(self, session: Session):
        self.session = session

    def create(self, client: Client) -> Client:
        """Create a new client"""
        self.session.add(client)
        self.session.flush()
        return client

    def get_by_id(self, client_id: int) -> Optional[Client]:
        """Get client by ID"""
        return self.session.query(Client).filter(Client.id == client_id).first()

    def get_by_phone(self, phone: str) -> Optional[Client]:
        """Get client by phone number"""
        return self.session.query(Client).filter(Client.phone == phone).first()

    def get_all(self) -> List[Client]:
        """Get all clients"""
        return self.session.query(Client).all()

    def search(self, query: str) -> List[Client]:
        """Search clients by name, phone, or email"""
        search_pattern = f"%{query}%"
        return (
            self.session.query(Client)
            .filter(
                (Client.first_name.like(search_pattern))
                | (Client.last_name.like(search_pattern))
                | (Client.phone.like(search_pattern))
                | (Client.email.like(search_pattern))
            )
            .all()
        )

    def update(self, client: Client) -> Client:
        """Update client"""
        self.session.flush()
        return client

    def delete(self, client_id: int) -> bool:
        """Delete client"""
        client = self.get_by_id(client_id)
        if client:
            self.session.delete(client)
            self.session.flush()
            return True
        return False
