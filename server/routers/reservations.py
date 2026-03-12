from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta
from typing import List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from server.schemas.reservation import (
    ReservationCreate,
    ReservationResponse,
    ReservationStatusUpdate,
    ReservationPaymentAdd,
    PaymentDetail,
    PieceAvailableResponse,
    PieceDetail,
    ClientDetail
)
from database.models.reservation import Reservation
from database.models.reservation_item import ReservationItem
from database.models.payment import Payment
from database.models.client import Client
from database.models.piece import Piece
from database.models.cleaning_queue import CleaningQueue
from database.repositories.reservation_repository import ReservationRepository
from database.repositories.piece_repository import PieceRepository
from business.services.availability_checker import AvailabilityChecker
from business.services.pants_length_matcher import PantsLengthMatcher
from server.helpers import get_db
from config.enums import ReservationStatus, PaymentType, PaymentMethod

router = APIRouter(prefix="/reservations", tags=["reservations"])

DEPOSIT_THRESHOLD = 2000

def _get_piece_details(ri: ReservationItem) -> PieceDetail:
    p = ri.piece
    from config.enums import PieceType, SeriesCategory
    
    pt_label = "—"
    if p.category == SeriesCategory.COSTUME and p.piece_type:
        pt_map = {PieceType.JACKET: "Jacket", PieceType.VEST: "Vest", PieceType.PANTS: "Pants"}
        pt_label = pt_map.get(p.piece_type, "Costume Piece")
    elif p.category:
        pt_label = p.category.value.capitalize()
        
    return PieceDetail(
        display_id=p.display_id,
        type=pt_label,
        size=p.display_size,
        condition=p.condition.value.capitalize() if p.condition else "Good",
        serie_name=p.series.series_name if p.series else "—"
    )

def _build_reservation_response(r: Reservation) -> dict:
    from config.enums import ReservationStatus
    
    status_label_map = {
        ReservationStatus.PENDING: "Unconfirmed",
        ReservationStatus.CONFIRMED: "Confirmed",
        ReservationStatus.PICKED_UP: "Picked Up",
        ReservationStatus.RETURNED: "Returned",
        ReservationStatus.CLEANING: "Cleaning",
        ReservationStatus.CANCELLED: "Cancelled",
    }
    
    # Deriving status logic based on requirements
    total_paid = r.total_paid
    if r.status in [ReservationStatus.PENDING, ReservationStatus.CONFIRMED]:
        status_key = "unconfirmed" if total_paid < DEPOSIT_THRESHOLD else "confirmed"
    else:
        status_key = r.status.value

    status_label = status_label_map.get(r.status, "Unknown")
    # For UI filters, we might want to override label if it's derived
    if status_key == "unconfirmed": status_label = "Unconfirmed"
    if status_key == "confirmed": status_label = "Confirmed"

    if total_paid <= 0:
        payment_label = "Unpaid"
    elif total_paid < r.total_price:
        payment_label = "Partial"
    else:
        payment_label = "Paid"

    pieces_str = ", ".join(ri.piece.display_id for ri in r.reservation_items) if r.reservation_items else ""
    client_name = r.client.full_name if r.client else "—"
    start_text = r.start_date.strftime("%d/%m/%Y")
    end_text = r.end_date.strftime("%d/%m/%Y")
    id_text = f"#{r.id}"
    
    search_blob = " ".join([
        id_text, client_name.lower(), pieces_str.lower(),
        start_text, end_text, status_label.lower(), payment_label.lower()
    ])

    return {
        "id": r.id,
        "id_text": id_text,
        "client": client_name,
        "pieces": pieces_str,
        "start_date": r.start_date,
        "end_date": r.end_date,
        "start_text": start_text,
        "end_text": end_text,
        "status_key": status_key,
        "status_label": status_label,
        "payment_label": payment_label,
        "total_price": float(r.total_price),
        "total_paid": float(total_paid),
        "search_blob": search_blob,
        "created_at": r.created_at.strftime("%d/%m/%Y") if r.created_at else "—",
        "notes": r.notes or "",
        "client_detail": ClientDetail(
            client_id=r.client.id,
            full_name=r.client.full_name,
            phone_display=r.client.phone or "—", # Added phone usage
            email=""
        ) if r.client else None,
        "pieces_detail": [_get_piece_details(ri) for ri in r.reservation_items],
        "payments_detail": [
            PaymentDetail(
                payment_id=pm.id,
                date=pm.payment_date.strftime("%d/%m/%Y"),
                amount=float(pm.amount),
                method=pm.payment_method.value.title() if hasattr(pm.payment_method, 'value') else str(pm.payment_method).title(),
                type=pm.payment_type.value.title() if hasattr(pm.payment_type, 'value') else str(pm.payment_type).title()
            ) for pm in r.payments
        ]
    }


@router.get("/", response_model=List[ReservationResponse])
def get_reservations(db: Session = Depends(get_db)):
    repo = ReservationRepository(db)
    reservations = repo.get_all()
    # Sort by ID descending so newest is first
    reservations.sort(key=lambda x: x.id, reverse=True)
    return [_build_reservation_response(r) for r in reservations]





@router.post("/", response_model=ReservationResponse)
def create_reservation(payload: ReservationCreate, db: Session = Depends(get_db)):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=400, detail="End date must be >= start date")
    
    if len(payload.pieces) == 0:
        raise HTTPException(status_code=400, detail="At least 1 piece must be selected")
        
    if payload.total_price <= 0:
        raise HTTPException(status_code=400, detail="Total price must be > 0")
        
    if payload.deposit > payload.total_price:
        raise HTTPException(status_code=400, detail="Deposit must be <= total price")

    start_dt = datetime.combine(payload.start_date, datetime.min.time())
    end_dt = datetime.combine(payload.end_date, datetime.max.time())
    checker = AvailabilityChecker(db)
    matcher = PantsLengthMatcher(db)
    piece_repo = PieceRepository(db)
    
    # Prepare to store selected pieces
    assigned_pieces = []
    
    for ps in payload.pieces:
        # ps: piece_type, size, series_id, price
        # We need to find the best available Piece
        available_ids = checker.get_available_pieces_for_series(ps.series_id, start_dt, end_dt)
        if not available_ids:
            raise HTTPException(status_code=400, detail=f"No available pieces for series {ps.series_id}")
            
        pieces_objs = [piece_repo.get_by_id(pid) for pid in available_ids]
        
        # Filter by piece_type
        # piece_type string might be "j" or "Jacket"
        pt_mapping = {"jacket": "j", "vest": "v", "pants": "p"}
        pt_val = pt_mapping.get(ps.piece_type.lower(), ps.piece_type.lower()[0])
        
        filtered = [p for p in pieces_objs if p.piece_type and p.piece_type.value.lower() == pt_val]
        if not filtered and pt_val == "s": # Shoes?
            filtered = [p for p in pieces_objs if p.category and p.category.value == "SHOES"]
        if not filtered and ps.piece_type.lower() == "chemise":
            filtered = [p for p in pieces_objs if p.category and p.category.value == "CHEMISE"]
            
        # Filter by size
        if ps.size:
            if ps.size.isdigit():
                size_num = int(ps.size)
                filtered = [p for p in filtered if p.size_numeric == size_num]
            else:
                filtered = [p for p in filtered if p.size_text and p.size_text.value == ps.size]
                
        if not filtered:
            raise HTTPException(status_code=400, detail=f"Cannot find available {ps.piece_type} size {ps.size}")

        selected_piece = None
        
        # Pants Length Algorithm
        if pt_val == "p" and payload.client_pants_length:
            # We must apply pants matching
            desired_length = payload.client_pants_length
            best_diff = 99999
            
            # Custom sorting: exact match > smallest diff above > smallest diff below
            for p in filtered:
                if not p.current_length:
                    continue
                diff = p.current_length - desired_length
                # We can score it:
                if diff == 0:
                    score = 0
                elif diff > 0:
                    score = diff * 1  # positive diff
                else:
                    score = abs(diff) * 2 # penalize negative diff more so we prefer above
                
                if score < best_diff:
                    best_diff = score
                    selected_piece = p
            
            if not selected_piece:
                selected_piece = filtered[0] # Fallback
        else:
            selected_piece = filtered[0]
            
        assigned_pieces.append(selected_piece)
        
    # Check for duplicate pieces locally just in case
    if len(set([p.id for p in assigned_pieces])) != len(assigned_pieces):
        raise HTTPException(status_code=400, detail="Assignment logic error: Duplicate pieces assigned")

    # Create Reservation
    try:
        new_res = Reservation(
            client_id=payload.client_id,
            start_date=payload.start_date,
            end_date=payload.end_date,
            total_price=payload.total_price,
            status=ReservationStatus.PENDING,
            notes=payload.notes
        )
        db.add(new_res)
        db.flush()
        
        # Add items
        for ap in assigned_pieces:
            db.add(ReservationItem(reservation_id=new_res.id, piece_id=ap.id))
            
        # Add payment if deposit > 0
        if payload.deposit > 0:
            db.add(Payment(
                reservation_id=new_res.id,
                amount=payload.deposit,
                payment_type=PaymentType.ADVANCE,
                payment_method=PaymentMethod(payload.payment_method) if payload.payment_method in [e.value for e in PaymentMethod] else PaymentMethod.CASH
            ))
            
        db.commit()
        db.refresh(new_res)
        return _build_reservation_response(new_res)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{reservation_id}/status", response_model=ReservationResponse)
def update_reservation_status(reservation_id: int, payload: ReservationStatusUpdate, db: Session = Depends(get_db)):
    repo = ReservationRepository(db)
    r = repo.get_by_id(reservation_id)
    if not r:
        raise HTTPException(status_code=404, detail="Reservation not found")
        
    new_status = payload.status.lower()
    mapping = {
        "unconfirmed": ReservationStatus.PENDING,
        "confirmed": ReservationStatus.CONFIRMED,
        "picked_up": ReservationStatus.PICKED_UP,
        "returned": ReservationStatus.RETURNED,
        "cancelled": ReservationStatus.CANCELLED,
        "completed": ReservationStatus.COMPLETED
    }
    
    if new_status in mapping:
        r.status = mapping[new_status]
        
        # Rule: Picked Up → Returned triggers Cleaning Queue
        from config.enums import ReservationStatus
        if r.status == ReservationStatus.RETURNED:
            for item in r.reservation_items:
                # Check if piece is already in cleaning
                existing = db.query(CleaningQueue).filter(
                    CleaningQueue.piece_id == item.piece_id,
                    CleaningQueue.completed == False
                ).first()
                
                if not existing:
                    db.add(CleaningQueue(
                        piece_id=item.piece_id,
                        expected_ready_time=datetime.now() + timedelta(hours=24)
                    ))
    else:
        raise HTTPException(status_code=400, detail=f"Invalid status: {new_status}")
        
    db.commit()
    db.refresh(r)
    return _build_reservation_response(r)


@router.post("/{reservation_id}/payments", response_model=ReservationResponse)
def add_payment(reservation_id: int, payload: ReservationPaymentAdd, db: Session = Depends(get_db)):
    repo = ReservationRepository(db)
    r = repo.get_by_id(reservation_id)
    if not r:
        raise HTTPException(status_code=404, detail="Reservation not found")
        
    payment = Payment(
        reservation_id=r.id,
        amount=payload.amount,
        payment_type=PaymentType.FULL if (r.total_paid + payload.amount) >= r.total_price else PaymentType.REMAINING,
        payment_method=PaymentMethod(payload.payment_method) if payload.payment_method in [e.value for e in PaymentMethod] else PaymentMethod.CASH,
        notes=payload.notes
    )
    db.add(payment)
    db.commit()
    db.refresh(r)
    return _build_reservation_response(r)


@router.get("/availability-summary")
def get_availability_summary(
    start_date: date = Query(...), 
    end_date: date = Query(...), 
    db: Session = Depends(get_db)
):
    # Performance Optimization:
    # 1. Fetch all pieces once
    # 2. Fetch all reservations overlapping the entire range once
    # 3. Process availability in memory
    
    piece_repo = PieceRepository(db)
    res_repo = ReservationRepository(db)
    from config.enums import Condition, ReservationStatus

    all_pieces = piece_repo.get_all()
    total_count = len(all_pieces)
    
    # Pre-filter unusable pieces (lost or damaged)
    usable_pieces = [
        p for p in all_pieces 
        if not p.is_lost and p.condition != Condition.DAMAGED
    ]
    usable_piece_ids = {p.id for p in usable_pieces}
    
    # Fetch all reservations overlapping the entire requested period
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())
    overlapping_res = res_repo.get_overlapping_reservations(start_dt, end_dt)
    
    # Build a map of piece_id -> list of (res_start, res_end)
    piece_reservations = {}
    for res in overlapping_res:
        if res.status == ReservationStatus.CANCELLED:
            continue
        for item in res.reservation_items:
            if item.piece_id not in piece_reservations:
                piece_reservations[item.piece_id] = []
            piece_reservations[item.piece_id].append((res.start_date, res.end_date))

    summary = {}
    curr = start_date
    while curr <= end_date:
        available_count = 0
        
        # Check availability for each usable piece for THIS specific day
        for pid in usable_piece_ids:
            booked = False
            for r_start, r_end in piece_reservations.get(pid, []):
                # Check if 'curr' falls within [r_start, r_end]
                if r_start <= curr <= r_end:
                    booked = True
                    break
            if not booked:
                available_count += 1
        
        # State logic
        if total_count == 0:
            state = "open"
        elif available_count == 0:
            state = "full"
        elif available_count < (total_count * 0.3):
            state = "limited"
        else:
            state = "open"
            
        summary[curr.isoformat()] = {
            "available": available_count,
            "total": total_count,
            "state": state
        }
        curr += timedelta(days=1)
        
    return summary


@router.get("/available-pieces/", response_model=List[PieceAvailableResponse])
def get_available_pieces(
    start_date: date = Query(...), 
    end_date: date = Query(...), 
    db: Session = Depends(get_db)
):
    # Performance Optimization: Bulk fetch overlapping reservations
    start_dt = datetime.combine(start_date, datetime.min.time())
    end_dt = datetime.combine(end_date, datetime.max.time())
    
    piece_repo = PieceRepository(db)
    res_repo = ReservationRepository(db)
    from config.enums import ReservationStatus, Condition

    all_pieces = piece_repo.get_all()
    overlapping_res = res_repo.get_overlapping_reservations(start_dt, end_dt)
    
    # Set of piece IDs that are ALREADY booked
    booked_piece_ids = set()
    for res in overlapping_res:
        if res.status == ReservationStatus.CANCELLED:
            continue
        for item in res.reservation_items:
            booked_piece_ids.add(item.piece_id)
    
    available_pieces = []
    EXTRA_PRICE = {"chemise": 1000, "shoes": 1000, "accessoire": 0}
    
    for p in all_pieces:
        # Check basic condition
        if p.is_lost or p.condition == Condition.DAMAGED:
            continue
            
        # Check if booked
        if p.id in booked_piece_ids:
            continue
            
        # Enriched bit
        piece_type_label = "—"
        if p.piece_type:
            pt_map = {"j": "Jacket", "v": "Vest", "p": "Pants"}
            piece_type_label = pt_map.get(p.piece_type.value.lower(), p.piece_type.value.capitalize())
        elif p.category:
            piece_type_label = p.category.value.capitalize()
        
        price = 0.0
        if p.category:
            price = EXTRA_PRICE.get(p.category.value.lower(), 0.0)
        
        available_pieces.append(PieceAvailableResponse(
            piece_id=p.id,
            display_id=p.display_id,
            series_id=p.series_id or 0,
            series_name=p.series.series_name if p.series else (getattr(p, 'name', "—") or "—"),
            series_type=p.series.costume_type.value if p.series and p.series.costume_type else None,
            series_price=float(p.series.default_rental_price) if p.series and p.series.default_rental_price else 0.0,
            size=p.display_size,
            price=price,
            piece_type=piece_type_label,
            condition=p.condition.value.capitalize() if p.condition else "Good",
            current_length=p.current_length
        ))
            
    return available_pieces


@router.get("/{reservation_id}", response_model=ReservationResponse)
def get_reservation(reservation_id: int, db: Session = Depends(get_db)):
    repo = ReservationRepository(db)
    r = repo.get_by_id(reservation_id)
    if not r:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return _build_reservation_response(r)

