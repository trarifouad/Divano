"""
Client Schemas — Pydantic models for request/response validation.
"""

from datetime import datetime, date
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, field_validator
from server.helpers.validators import validate_phone, validate_full_name, format_phone_storage


# ──────────────────────────────────────────────
#  REQUEST SCHEMAS
# ──────────────────────────────────────────────


class ClientCreate(BaseModel):
    """Schema for creating a new client."""

    full_name: str
    phone: str
    notes: Optional[str] = None

    @field_validator("full_name")
    @classmethod
    def check_full_name(cls, v: str) -> str:
        return validate_full_name(v)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str) -> str:
        return validate_phone(v)


class ClientUpdate(BaseModel):
    """Schema for updating a client (all fields optional)."""

    full_name: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator("full_name")
    @classmethod
    def check_full_name(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return validate_full_name(v)
        return v

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return validate_phone(v)
        return v


# ──────────────────────────────────────────────
#  RESPONSE SCHEMAS
# ──────────────────────────────────────────────


class ClientResponse(BaseModel):
    """Full client response with computed fields."""

    id: int
    full_name: str
    phone: str
    phone_display: str
    notes: Optional[str] = None
    is_active: bool = True
    total_reservations: int = 0
    outstanding_balance: float = 0.0
    last_rental: Optional[date] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ClientStatsResponse(BaseModel):
    """Stats bar data: total / active / inactive counts."""

    total_clients: int
    active_clients: int
    inactive_clients: int


# ──────────────────────────────────────────────
#  CLIENT HISTORY / PROFILE SCHEMAS
# ──────────────────────────────────────────────


class ClientReservationSummary(BaseModel):
    """Lightweight reservation info for client history view."""

    id: int
    start_date: date
    end_date: date
    status: str
    total_price: float
    total_paid: float = 0.0
    remaining_balance: float = 0.0
    pieces_count: int = 0
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ClientHistoryResponse(BaseModel):
    """Full client profile with reservation history."""

    client: ClientResponse
    stats: dict
    reservations: List[ClientReservationSummary]