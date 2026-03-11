"""
Client Repository — Data Access Layer

All database operations for the Client model.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from database.models import Client, Reservation, Payment


class ClientRepository:
    """Handle all database operations for clients."""

    def __init__(self, session: Session):
        self.session = session

    # ──────────────────────────────────────────
    #  CREATE
    # ──────────────────────────────────────────

    def create(self, client: Client) -> Client:
        """Create a new client."""
        self.session.add(client)
        self.session.flush()
        return client

    # ──────────────────────────────────────────
    #  READ — Single
    # ──────────────────────────────────────────

    def get_by_id(self, client_id: int) -> Optional[Client]:
        """Get client by ID."""
        return self.session.query(Client).filter(Client.id == client_id).first()

    def get_by_phone(self, phone: str) -> Optional[Client]:
        """Get client by phone number."""
        return self.session.query(Client).filter(Client.phone == phone).first()

    # ──────────────────────────────────────────
    #  READ — Multiple / Filtered
    # ──────────────────────────────────────────

    def get_all(self) -> List[Client]:
        """Get all clients ordered by ID."""
        return self.session.query(Client).order_by(Client.id.asc()).all()

    def get_active(self) -> List[Client]:
        """Get only active clients."""
        return (
            self.session.query(Client)
            .filter(Client.is_active == True)
            .order_by(Client.id.asc())
            .all()
        )

    def get_inactive(self) -> List[Client]:
        """Get only inactive clients."""
        return (
            self.session.query(Client)
            .filter(Client.is_active == False)
            .order_by(Client.id.asc())
            .all()
        )

    def search(self, query: str) -> List[Client]:
        """Search clients by full_name or phone."""
        search_pattern = f"%{query}%"
        return (
            self.session.query(Client)
            .filter(
                (Client.full_name.ilike(search_pattern))
                | (Client.phone.ilike(search_pattern))
            )
            .order_by(Client.id.asc())
            .all()
        )

    # ──────────────────────────────────────────
    #  READ — Counts
    # ──────────────────────────────────────────

    def count_all(self) -> int:
        """Count total clients."""
        return self.session.query(func.count(Client.id)).scalar() or 0

    def count_active(self) -> int:
        """Count active clients."""
        return (
            self.session.query(func.count(Client.id))
            .filter(Client.is_active == True)
            .scalar()
            or 0
        )

    def count_inactive(self) -> int:
        """Count inactive clients."""
        return (
            self.session.query(func.count(Client.id))
            .filter(Client.is_active == False)
            .scalar()
            or 0
        )

    # ──────────────────────────────────────────
    #  READ — Client History & Stats
    # ──────────────────────────────────────────

    def get_client_with_stats(self, client_id: int) -> Optional[Dict[str, Any]]:
        """Get client with computed stats (total_reservations, outstanding_balance).

        Returns None if client not found.
        """
        client = self.get_by_id(client_id)
        if not client:
            return None

        return {
            "client": client,
            "total_reservations": client.total_reservations,
            "outstanding_balance": client.outstanding_balance,
        }

    def get_client_history(self, client_id: int) -> Optional[Dict[str, Any]]:
        """Get full client profile: client data + reservation history.

        Returns None if client not found.
        Reservations are ordered by most recent first.
        """
        client = self.get_by_id(client_id)
        if not client:
            return None

        # Get all reservations for this client, most recent first
        reservations = (
            self.session.query(Reservation)
            .filter(Reservation.client_id == client_id)
            .order_by(desc(Reservation.created_at))
            .all()
        )

        # Get the last rental date
        last_reservation = (
            self.session.query(Reservation)
            .filter(Reservation.client_id == client_id)
            .order_by(desc(Reservation.start_date))
            .first()
        )
        last_rental = last_reservation.start_date if last_reservation else None

        return {
            "client": client,
            "stats": {
                "total_reservations": client.total_reservations,
                "outstanding_balance": client.outstanding_balance,
            },
            "reservations": reservations,
            "last_rental": last_rental,
        }

    def get_last_rental_date(self, client_id: int):
        """Get the most recent reservation start_date for a client."""
        reservation = (
            self.session.query(Reservation)
            .filter(Reservation.client_id == client_id)
            .order_by(desc(Reservation.start_date))
            .first()
        )
        return reservation.start_date if reservation else None

    # ──────────────────────────────────────────
    #  READ — Duplicate Check
    # ──────────────────────────────────────────

    def phone_exists(self, phone: str, exclude_id: Optional[int] = None) -> bool:
        """Check if a phone number already exists.

        Args:
            phone: The phone number to check.
            exclude_id: Exclude this client ID (used during updates).
        """
        query = self.session.query(Client).filter(Client.phone == phone)
        if exclude_id is not None:
            query = query.filter(Client.id != exclude_id)
        return query.first() is not None

    # ──────────────────────────────────────────
    #  UPDATE
    # ──────────────────────────────────────────

    def update(self, client: Client) -> Client:
        """Update client (flush changes to DB)."""
        self.session.flush()
        return client

    def toggle_status(self, client_id: int) -> Optional[Client]:
        """Toggle client is_active status.

        Returns None if client not found.
        """
        client = self.get_by_id(client_id)
        if not client:
            return None

        client.is_active = not client.is_active
        self.session.flush()
        return client

    # ──────────────────────────────────────────
    #  DELETE
    # ──────────────────────────────────────────

    def delete(self, client_id: int) -> bool:
        """Hard delete client. Returns False if not found."""
        client = self.get_by_id(client_id)
        if client:
            self.session.delete(client)
            self.session.flush()
            return True
        return False
