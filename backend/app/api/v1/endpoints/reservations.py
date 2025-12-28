"""
Reservations API Endpoints
"""

from typing import List, Optional
from datetime import date
from fastapi import APIRouter, HTTPException, status, Query
from sqlalchemy import select, and_

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....models.reservation import Reservation, ReservationStatus
from ....models.pricing import PromotionalOffer
from ....schemas import ReservationCreate, ReservationUpdate, ReservationResponse


router = APIRouter(prefix="/reservations", tags=["Reservations"])


async def get_room_with_ownership(
    room_id: int,
    user_id: int,
    db
) -> Room:
    """Get room and verify ownership."""
    result = await db.execute(
        select(Room)
        .join(Hotel)
        .where(Room.id == room_id)
        .where(Hotel.owner_id == user_id)
    )
    room = result.scalar_one_or_none()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chambre non trouvée ou accès non autorisé"
        )
    return room


@router.get("/hotel/{hotel_id}", response_model=List[ReservationResponse])
async def list_reservations(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    status_filter: Optional[ReservationStatus] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100
):
    """List reservations for a hotel."""
    # Verify ownership
    result = await db.execute(
        select(Hotel)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hôtel non trouvé"
        )
    
    # Build query
    query = (
        select(Reservation)
        .join(Room)
        .where(Room.hotel_id == hotel_id)
    )
    
    if status_filter:
        query = query.where(Reservation.status == status_filter)
    if from_date:
        query = query.where(Reservation.check_in >= from_date)
    if to_date:
        query = query.where(Reservation.check_out <= to_date)
    
    query = query.order_by(Reservation.check_in.desc()).offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation(
    reservation_data: ReservationCreate,
    db: DbSession,
    current_user: CurrentUser
):
    """Create a new reservation."""
    room = await get_room_with_ownership(reservation_data.room_id, current_user.id, db)
    
    # Validate dates
    if reservation_data.check_out <= reservation_data.check_in:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La date de départ doit être après la date d'arrivée"
        )
    
    nights = (reservation_data.check_out - reservation_data.check_in).days
    
    # Calculate price
    room_price = room.base_price
    total_price = room_price * nights
    discount = 0
    
    # Apply promo code if provided
    if reservation_data.promo_code:
        promo_result = await db.execute(
            select(PromotionalOffer)
            .where(PromotionalOffer.code == reservation_data.promo_code)
            .where(PromotionalOffer.hotel_id == room.hotel_id)
            .where(PromotionalOffer.is_active == True)
        )
        promo = promo_result.scalar_one_or_none()
        
        if promo and promo.is_valid:
            if nights >= promo.min_nights:
                if promo.discount_percent:
                    discount = total_price * (promo.discount_percent / 100)
                elif promo.discount_amount:
                    discount = min(promo.discount_amount, total_price)
                
                # Update promo usage
                promo.current_uses += 1
    
    final_price = total_price - discount
    
    # Create reservation
    reservation = Reservation(
        room_id=reservation_data.room_id,
        guest_name=reservation_data.guest_name,
        guest_email=reservation_data.guest_email,
        guest_phone=reservation_data.guest_phone,
        guest_country=reservation_data.guest_country,
        adults=reservation_data.adults,
        children=reservation_data.children,
        check_in=reservation_data.check_in,
        check_out=reservation_data.check_out,
        room_price_per_night=room_price,
        total_price=final_price,
        discount_applied=discount if discount > 0 else None,
        source=reservation_data.source,
        promo_code=reservation_data.promo_code,
        special_requests=reservation_data.special_requests,
        status=ReservationStatus.CONFIRMED
    )
    
    db.add(reservation)
    await db.flush()
    await db.refresh(reservation)
    
    return reservation


@router.get("/{reservation_id}", response_model=ReservationResponse)
async def get_reservation(
    reservation_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get reservation by ID."""
    result = await db.execute(
        select(Reservation)
        .join(Room)
        .join(Hotel)
        .where(Reservation.id == reservation_id)
        .where(Hotel.owner_id == current_user.id)
    )
    reservation = result.scalar_one_or_none()
    
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Réservation non trouvée"
        )
    
    return reservation


@router.put("/{reservation_id}", response_model=ReservationResponse)
async def update_reservation(
    reservation_id: int,
    update_data: ReservationUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    """Update reservation status."""
    result = await db.execute(
        select(Reservation)
        .join(Room)
        .join(Hotel)
        .where(Reservation.id == reservation_id)
        .where(Hotel.owner_id == current_user.id)
    )
    reservation = result.scalar_one_or_none()
    
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Réservation non trouvée"
        )
    
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(reservation, field, value)
    
    await db.flush()
    await db.refresh(reservation)
    
    return reservation


@router.delete("/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_reservation(
    reservation_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Cancel a reservation."""
    result = await db.execute(
        select(Reservation)
        .join(Room)
        .join(Hotel)
        .where(Reservation.id == reservation_id)
        .where(Hotel.owner_id == current_user.id)
    )
    reservation = result.scalar_one_or_none()
    
    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Réservation non trouvée"
        )
    
    reservation.status = ReservationStatus.CANCELLED
