from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import sys
import os

# Add parent directory to sys.path
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)

from server.schemas.client import ClientResponse, ClientCreate, ClientUpdate
from database.models.client import Client
from server.helpers import get_db

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("/", response_model=List[ClientResponse])
def get_clients(
    search: Optional[str] = Query(default=None),
    active_only: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(Client)

    if active_only:
        query = query.filter(Client.is_active == True)  # type: ignore[arg-type]

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Client.full_name.ilike(search_pattern)) | (Client.phone.ilike(search_pattern))
        )

    return query.order_by(Client.id.asc()).all()


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@router.post("/", response_model=ClientResponse)
def create_client(client_data: ClientCreate, db: Session = Depends(get_db)):
    existing_client = db.query(Client).filter(Client.phone == client_data.phone).first()
    if existing_client:
        raise HTTPException(status_code=400, detail="Phone number already exists")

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
        return client
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(client_id: int, client_data: ClientUpdate, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    update_data = client_data.model_dump(exclude_unset=True)

    if "phone" in update_data and update_data["phone"] != client.phone:
        duplicate_phone = (
            db.query(Client)
            .filter(Client.phone == update_data["phone"], Client.id != client_id)
            .first()
        )
        if duplicate_phone:
            raise HTTPException(status_code=400, detail="Phone number already exists")

    try:
        for key, value in update_data.items():
            setattr(client, key, value)

        db.commit()
        db.refresh(client)
        return client
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc))


@router.delete("/{client_id}")
def delete_client(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    if client.can_delete():
        db.delete(client)
        db.commit()
        return {"message": "Client deleted permanently", "mode": "hard_delete"}

    client.soft_delete()
    db.commit()
    return {
        "message": "Client has reservations, deactivated instead",
        "mode": "soft_delete",
    }
