"""
Client Manager - Orchestrate client-related workflows
"""

from sqlalchemy.orm import Session
from database.repositories.client_repository import ClientRepository
from database.models import Client
from utils.validators import validate_phone, validate_email


class ClientManager:
    """Manage client operations"""

    def __init__(self, session: Session):
        self.session = session
        self.client_repo = ClientRepository(session)

    def create_client(
        self,
        first_name: str,
        last_name: str,
        phone: str,
        email: str = None,
        address: str = None,
        notes: str = None,
    ) -> Client:
        """Create a new client with validation"""
        # Validate phone
        if not validate_phone(phone):
            raise ValueError(f"Invalid phone number: {phone}")

        # Validate email if provided
        if email and not validate_email(email):
            raise ValueError(f"Invalid email: {email}")

        # Check for duplicate phone
        existing = self.client_repo.get_by_phone(phone)
        if existing:
            raise ValueError(f"Client with phone {phone} already exists")

        # Create client
        client = Client(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            email=email,
            address=address,
            notes=notes,
        )

        return self.client_repo.create(client)

    def update_client(self, client_id: int, **kwargs) -> Client:
        """Update client information"""
        client = self.client_repo.get_by_id(client_id)
        if not client:
            raise ValueError(f"Client {client_id} not found")

        # Validate phone if being updated
        if "phone" in kwargs and kwargs["phone"] != client.phone:
            if not validate_phone(kwargs["phone"]):
                raise ValueError(f"Invalid phone number: {kwargs['phone']}")
            existing = self.client_repo.get_by_phone(kwargs["phone"])
            if existing:
                raise ValueError(f"Phone {kwargs['phone']} already in use")

        # Validate email if being updated
        if "email" in kwargs and kwargs["email"]:
            if not validate_email(kwargs["email"]):
                raise ValueError(f"Invalid email: {kwargs['email']}")

        # Update fields
        for key, value in kwargs.items():
            if hasattr(client, key):
                setattr(client, key, value)

        return self.client_repo.update(client)

    def get_client_history(self, client_id: int) -> dict:
        """Get client's rental history and statistics"""
        client = self.client_repo.get_by_id(client_id)
        if not client:
            raise ValueError(f"Client {client_id} not found")

        return {
            "client": client,
            "total_reservations": len(client.reservations),
            "active_reservations": [
                r for r in client.reservations if r.status == "active"
            ],
            "completed_reservations": [
                r for r in client.reservations if r.status == "completed"
            ],
        }
