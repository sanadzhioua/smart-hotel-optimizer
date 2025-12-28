"""
Rooms API Endpoints
"""

from typing import List
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....schemas import RoomCreate, RoomUpdate, RoomResponse


router = APIRouter(prefix="/rooms", tags=["Rooms"])


async def verify_hotel_ownership(
    hotel_id: int,
    user_id: int,
    db
) -> Hotel:
    """Verify user owns the hotel."""
    result = await db.execute(
        select(Hotel)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == user_id)
    )
    hotel = result.scalar_one_or_none()
    
    if not hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hôtel non trouvé ou accès non autorisé"
        )
    return hotel


@router.get("/hotel/{hotel_id}", response_model=List[RoomResponse])
async def list_rooms(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """List all rooms for a hotel."""
    await verify_hotel_ownership(hotel_id, current_user.id, db)
    
    result = await db.execute(
        select(Room).where(Room.hotel_id == hotel_id)
    )
    return result.scalars().all()


@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    room_data: RoomCreate,
    db: DbSession,
    current_user: CurrentUser
):
    """Create a new room type."""
    hotel = await verify_hotel_ownership(room_data.hotel_id, current_user.id, db)
    
    room = Room(**room_data.model_dump())
    
    db.add(room)
    await db.flush()
    
    # Update hotel total rooms
    rooms_result = await db.execute(
        select(func.sum(Room.room_count))
        .where(Room.hotel_id == room_data.hotel_id)
        .where(Room.is_active == True)
    )
    hotel.total_rooms = rooms_result.scalar() or 0
    
    await db.refresh(room)
    
    return room


@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(
    room_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get room by ID."""
    result = await db.execute(
        select(Room).where(Room.id == room_id)
    )
    room = result.scalar_one_or_none()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chambre non trouvée"
        )
    
    await verify_hotel_ownership(room.hotel_id, current_user.id, db)
    
    return room


@router.put("/{room_id}", response_model=RoomResponse)
async def update_room(
    room_id: int,
    room_data: RoomUpdate,
    db: DbSession,
    current_user: CurrentUser
):
    """Update room."""
    result = await db.execute(
        select(Room).where(Room.id == room_id)
    )
    room = result.scalar_one_or_none()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chambre non trouvée"
        )
    
    await verify_hotel_ownership(room.hotel_id, current_user.id, db)
    
    for field, value in room_data.model_dump(exclude_unset=True).items():
        setattr(room, field, value)
    
    await db.flush()
    await db.refresh(room)
    
    return room


@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_room(
    room_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Delete room."""
    result = await db.execute(
        select(Room).where(Room.id == room_id)
    )
    room = result.scalar_one_or_none()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chambre non trouvée"
        )
    
    await verify_hotel_ownership(room.hotel_id, current_user.id, db)
    
    await db.delete(room)
