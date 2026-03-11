"""
Client Manager - Orchestrate client-related workflows.
Handles the business logic between the API Layer (routers) and the Data Layer (repositories).
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from database.repositories.client_repository import ClientRepository
from database.models import Client
from server.helpers.validators import validate_phone, validate_full_name


class ClientManager:
    """Manage client operations with business logic."""

    def __init__(self, session: Session):
        self.session = session
        self.client_repo = ClientRepository(session)

    def create_client(
        self,
        full_name: str,
        phone: str,
        notes: str = None,
    ) -> Client:
        """Create a new client with validation and duplicate checks."""
        # 1. Business Validation
        clean_name = validate_full_name(full_name)
        clean_phone = validate_phone(phone)

        # 2. Duplicate Check
        if self.client_repo.phone_exists(clean_phone):
            raise ValueError(f"Un client avec le numéro {phone} existe déjà.")

        # 3. Create Model
        client = Client(
            full_name=clean_name,
            phone=clean_phone,
            notes=notes,
            is_active=True
        )

        # 4. Save via Repository
        return self.client_repo.create(client)

    def update_client(self, client_id: int, **kwargs) -> Client:
        """Update client information with validation."""
        client = self.client_repo.get_by_id(client_id)
        if not client:
            raise ValueError(f"Client {client_id} introuvable.")

        # Validate phone if being updated
        if "phone" in kwargs and kwargs["phone"] != client.phone:
            clean_phone = validate_phone(kwargs["phone"])
            if self.client_repo.phone_exists(clean_phone, exclude_id=client_id):
                raise ValueError(f"Le numéro {kwargs['phone']} est déjà utilisé par un autre client.")
            kwargs["phone"] = clean_phone

        # Validate name if being updated
        if "full_name" in kwargs:
            kwargs["full_name"] = validate_full_name(kwargs["full_name"])

        # Update fields
        for key, value in kwargs.items():
            if hasattr(client, key):
                setattr(client, key, value)

        return self.client_repo.update(client)

    def get_client_stats(self) -> Dict[str, int]:
        """Get global stats for the clients dashboard (Total/Active/Inactive)."""
        return {
            "total_clients": self.client_repo.count_all(),
            "active_clients": self.client_repo.count_active(),
            "inactive_clients": self.client_repo.count_inactive(),
        }

    def get_client_profile(self, client_id: int) -> Dict[str, Any]:
        """Get complete client profile including history and stats."""
        history = self.client_repo.get_client_history(client_id)
        if not history:
            raise ValueError(f"Client {client_id} introuvable.")
        
        return history

    def search_clients(self, query: str = None, active_only: bool = False) -> List[Client]:
        """Search and filter clients."""
        if query:
            return self.client_repo.search(query)
        
        if active_only:
            return self.client_repo.get_active()
            
        return self.client_repo.get_all()

    def toggle_client_status(self, client_id: int) -> Client:
        """Toggle active/inactive status."""
        client = self.client_repo.toggle_status(client_id)
        if not client:
            raise ValueError(f"Client {client_id} introuvable.")
        return client

    def delete_client(self, client_id: int) -> Dict[str, str]:
        """Smart delete logic."""
        client = self.client_repo.get_by_id(client_id)
        if not client:
            raise ValueError(f"Client {client_id} introuvable.")

        if client.can_delete():
            self.client_repo.delete(client_id)
            return {"message": "Client supprimé définitivement", "mode": "hard_delete"}
        
        client.soft_delete()
        self.session.flush()
        return {"message": "Client désactivé (historique conservé)", "mode": "soft_delete"}
