from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import date, datetime
from config.enums import ReservationStatus, PaymentMethod

class PieceSelection(BaseModel):
    piece_type: str
    size: Optional[str] = None
    series_id: int
    price: float
    series_name: Optional[str] = None

class ReservationCreate(BaseModel):
    client_id: int
    client_name: str
    client_phone: Optional[str] = None
    client_email: Optional[str] = None
    start_date: date
    end_date: date
    total_price: float
    deposit: float
    payment_method: str
    notes: Optional[str] = None
    client_pants_length: Optional[int] = None
    pieces: List[PieceSelection]

class PaymentDetail(BaseModel):
    payment_id: int
    date: str
    amount: float
    method: str
    type: str

class PieceDetail(BaseModel):
    display_id: str
    type: str
    size: str
    condition: str
    serie_name: str

class ClientDetail(BaseModel):
    client_id: int
    full_name: str
    phone_display: str
    email: str

class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_text: str
    client: str
    pieces: str
    start_date: date
    end_date: date
    start_text: str
    end_text: str
    status_key: str
    status_label: str
    payment_label: str
    total_price: float
    total_paid: float
    search_blob: str
    created_at: str
    notes: str
    client_detail: ClientDetail
    pieces_detail: List[PieceDetail]
    payments_detail: List[PaymentDetail]

class ReservationStatusUpdate(BaseModel):
    status: str

class ReservationPaymentAdd(BaseModel):
    amount: float
    payment_method: str
    notes: Optional[str] = None

class PieceAvailableResponse(BaseModel):
    piece_id: int
    display_id: str
    series_id: int
    series_name: str
    series_type: Optional[str] = None
    series_price: float
    size: str
    price: float
    piece_type: str
    condition: str
    current_length: Optional[int] = None
    modifications_count: int = 0
