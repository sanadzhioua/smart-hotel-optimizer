"""
Hotels API Endpoints
"""

from typing import List
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....schemas import HotelCreate, HotelUpdate, HotelResponse, HotelWithStats


router = APIRouter(prefix="/hotels", tags=["Hotels"])


@router.get("/", response_model=List[HotelResponse])
async def list_hotels(
    db: DbSession,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100
):
    """List all hotels for current user."""
    result = await db.execute(
        select(Hotel)
        .where(Hotel.owner_id == current_user.id)
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.post("/", response_model=HotelResponse, status_code=status.HTTP_201_CREATED)
async def create_hotel(
    hotel_data: HotelCreate,
    db: DbSession,
    current_user: CurrentUser
):
    """Create a new hotel."""
    hotel = Hotel(
        **hotel_data.model_dump(),
        owner_id=current_user.id
    )
    
    db.add(hotel)
    await db.flush()
    await db.refresh(hotel)
    
    return hotel


@router.get("/{hotel_id}", response_model=HotelWithStats)
async def get_hotel(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get hotel by ID with stats."""
    result = await db.execute(
        select(Hotel)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    hotel = result.scalar_one_or_none()
    
    if not hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hôtel non trouvé"
        )
    
    # Calculate stats (simplified)
    rooms_result = await db.execute(
        select(func.sum(Room.room_count))
        .where(Room.hotel_id == hotel_id)
        .where(Room.is_active == True)
    )
    total_rooms = rooms_result.scalar() or 0
    
    return HotelWithStats(
        **HotelResponse.model_validate(hotel).model_dump(),
        current_occupancy=0.0,  # TODO: Calculate from reservations
        average_daily_rate=0.0,
        revpar=0.0
    )


@router.put("/{hotel_id}", response_model=HotelResponse)
async def update_hotel(
    hotel_id: int,
    hotel_data: HotelUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    """Update hotel."""
    result = await db.execute(
        select(Hotel)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    hotel = result.scalar_one_or_none()
    
    if not hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hôtel non trouvé"
        )
    
    # Update fields
    for field, value in hotel_data.model_dump(exclude_unset=True).items():
        setattr(hotel, field, value)
    
    await db.flush()
    await db.refresh(hotel)
    
    return hotel


@router.delete("/{hotel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hotel(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Delete hotel."""
    result = await db.execute(
        select(Hotel)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    hotel = result.scalar_one_or_none()
    
    if not hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hôtel non trouvé"
        )
    
    await db.delete(hotel)
