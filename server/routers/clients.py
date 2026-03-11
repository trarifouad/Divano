"""
Client API Router — All client-related endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import sys
import os

# Add parent directory to sys.path
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)

from server.schemas.client import (
    ClientResponse,
    ClientCreate,
    ClientUpdate,
    ClientStatsResponse,
    ClientHistoryResponse,
    ClientReservationSummary,
)
from server.helpers.validators import format_phone_display
from database.models.client import Client
from database.repositories.client_repository import ClientRepository
from server.helpers import get_db

router = APIRouter(prefix="/clients", tags=["clients"])


# ──────────────────────────────────────────────
#  HELPERS
# ──────────────────────────────────────────────


def _build_client_response(client: Client, db: Session) -> dict:
    """Build a ClientResponse-compatible dict from a Client model instance."""
    repo = ClientRepository(db)
    last_rental = repo.get_last_rental_date(client.id)
    return {
        "id": client.id,
        "full_name": client.full_name,
        "phone": client.phone,
        "phone_display": client.phone_display,
        "notes": client.notes,
        "is_active": client.is_active,
        "total_reservations": client.total_reservations,
        "outstanding_balance": client.outstanding_balance,
        "last_rental": last_rental,
        "created_at": client.created_at,
        "updated_at": client.updated_at,
    }


# ──────────────────────────────────────────────
#  STATS
# ──────────────────────────────────────────────


@router.get("/stats", response_model=ClientStatsResponse)
def get_client_stats(db: Session = Depends(get_db)):
    """Get client stats: total, active, inactive counts.

    Used by the stats bar at the top of the clients page.
    """
    repo = ClientRepository(db)
    return {
        "total_clients": repo.count_all(),
        "active_clients": repo.count_active(),
        "inactive_clients": repo.count_inactive(),
    }


# ──────────────────────────────────────────────
#  LIST / SEARCH
# ──────────────────────────────────────────────


@router.get("/", response_model=List[ClientResponse])
def get_clients(
    search: Optional[str] = Query(default=None),
    status: Optional[str] = Query(default=None, description="Filter: 'active', 'inactive', or None for all"),
    db: Session = Depends(get_db),
):
    """Get all clients with optional search and status filter.

    Query params:
        - search: search by name or phone
        - status: 'active', 'inactive', or omit for all
    """
    repo = ClientRepository(db)

    # Apply status filter
    if status == "active":
        clients = repo.get_active()
    elif status == "inactive":
        clients = repo.get_inactive()
    else:
        clients = repo.get_all()

    # Apply search on top of the filtered list
    if search:
        search_lower = search.lower()
        clients = [
            c
            for c in clients
            if search_lower in c.full_name.lower()
            or search_lower in c.phone.lower()
        ]

    return [_build_client_response(c, db) for c in clients]


# ──────────────────────────────────────────────
#  GET SINGLE CLIENT
# ──────────────────────────────────────────────


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    """Get a single client by ID."""
    repo = ClientRepository(db)
    client = repo.get_by_id(client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return _build_client_response(client, db)


# ──────────────────────────────────────────────
#  CLIENT HISTORY / PROFILE
# ──────────────────────────────────────────────


@router.get("/{client_id}/history", response_model=ClientHistoryResponse)
def get_client_history(client_id: int, db: Session = Depends(get_db)):
    """Get full client profile with reservation history.

    Used by the 'view client profile' dialog (eye icon).
    """
    repo = ClientRepository(db)
    history = repo.get_client_history(client_id)
    if not history:
        raise HTTPException(status_code=404, detail="Client not found")

    client = history["client"]
    client_data = _build_client_response(client, db)

    # Build reservation summaries
    reservation_summaries = []
    for r in history["reservations"]:
        reservation_summaries.append({
            "id": r.id,
            "start_date": r.start_date,
            "end_date": r.end_date,
            "status": r.status.value if hasattr(r.status, "value") else str(r.status),
            "total_price": r.total_price,
            "total_paid": r.total_paid,
            "remaining_balance": r.remaining_balance,
            "pieces_count": len(r.reservation_items),
            "created_at": r.created_at,
        })

    return {
        "client": client_data,
        "stats": history["stats"],
        "reservations": reservation_summaries,
    }


# ──────────────────────────────────────────────
#  CREATE
# ──────────────────────────────────────────────


@router.post("/", response_model=ClientResponse)
def create_client(client_data: ClientCreate, db: Session = Depends(get_db)):
    """Create a new client.

    Validates phone format and checks for duplicates.
    Phone is automatically cleaned (spaces/dashes stripped) by the schema validator.
    """
    repo = ClientRepository(db)

    # Check duplicate phone
    if repo.phone_exists(client_data.phone):
        raise HTTPException(status_code=400, detail="Ce numéro de téléphone existe déjà")

    try:
        client = Client(
            full_name=client_data.full_name,
            phone=client_data.phone,
            notes=client_data.notes,
            is_active=True,
        )
        db.add(client)
        db.commit()
        db.refresh(client)
        return _build_client_response(client, db)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))


# ──────────────────────────────────────────────
#  UPDATE
# ──────────────────────────────────────────────


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(client_id: int, client_data: ClientUpdate, db: Session = Depends(get_db)):
    """Update an existing client.

    All fields are optional. Phone is validated and checked for duplicates.
    """
    repo = ClientRepository(db)
    client = repo.get_by_id(client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    update_data = client_data.model_dump(exclude_unset=True)

    # Check duplicate phone (if phone is being changed)
    if "phone" in update_data and update_data["phone"] != client.phone:
        if repo.phone_exists(update_data["phone"], exclude_id=client_id):
            raise HTTPException(status_code=400, detail="Ce numéro de téléphone existe déjà")

    try:
        for key, value in update_data.items():
            setattr(client, key, value)

        db.commit()
        db.refresh(client)
        return _build_client_response(client, db)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))


# ──────────────────────────────────────────────
#  TOGGLE STATUS (Activate / Deactivate)
# ──────────────────────────────────────────────


@router.patch("/{client_id}/toggle-status", response_model=ClientResponse)
def toggle_client_status(client_id: int, db: Session = Depends(get_db)):
    """Toggle a client's active/inactive status.

    - Active → Inactive
    - Inactive → Active
    """
    repo = ClientRepository(db)
    client = repo.toggle_status(client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    db.commit()
    status_label = "activé" if client.is_active else "désactivé"
    return _build_client_response(client, db)


# ──────────────────────────────────────────────
#  DELETE
# ──────────────────────────────────────────────


@router.delete("/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db)):
    """Smart delete: hard delete if no reservations, soft delete otherwise.

    - No reservations → permanently deleted
    - Has reservations → deactivated (soft delete)
    """
    repo = ClientRepository(db)
    client = repo.get_by_id(client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    if client.can_delete():
        db.delete(client)
        db.commit()
        return {"message": "Client supprimé définitivement", "mode": "hard_delete"}

    client.soft_delete()
    db.commit()
    return {
        "message": "Client a des réservations, désactivé au lieu de supprimé",
        "mode": "soft_delete",
    }
