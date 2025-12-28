"""
Dashboard API Endpoints - KPIs and Analytics
"""

from typing import List
from datetime import date, timedelta
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select, func, and_

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....models.reservation import Reservation, ReservationStatus, BookingSource
from ....schemas import DashboardKPIs, OccupancyTrend, RevenueBySource


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/{hotel_id}/kpis", response_model=DashboardKPIs)
async def get_dashboard_kpis(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get key performance indicators for hotel dashboard."""
    
    # Verify ownership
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
    
    today = date.today()
    month_start = today.replace(day=1)
    
    # Get total rooms
    rooms_result = await db.execute(
        select(func.sum(Room.room_count))
        .where(Room.hotel_id == hotel_id)
        .where(Room.is_active == True)
    )
    total_rooms = rooms_result.scalar() or 0
    
    # Get occupied rooms today
    occupied_result = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in <= today)
        .where(Reservation.check_out > today)
        .where(Reservation.status.in_([
            ReservationStatus.CONFIRMED,
            ReservationStatus.CHECKED_IN
        ]))
    )
    occupied_rooms = occupied_result.scalar() or 0
    
    # Calculate occupancy rate
    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
    
    # Get today's revenue
    today_revenue_result = await db.execute(
        select(func.sum(Reservation.total_price))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in == today)
        .where(Reservation.status != ReservationStatus.CANCELLED)
    )
    revenue_today = today_revenue_result.scalar() or 0
    
    # Get month revenue
    month_revenue_result = await db.execute(
        select(func.sum(Reservation.total_price))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
        .where(Reservation.check_in <= today)
        .where(Reservation.status != ReservationStatus.CANCELLED)
    )
    revenue_month = month_revenue_result.scalar() or 0
    
    # Average daily rate
    adr_result = await db.execute(
        select(func.avg(Reservation.room_price_per_night))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
        .where(Reservation.status != ReservationStatus.CANCELLED)
    )
    adr = adr_result.scalar() or 0
    
    # RevPAR (Revenue Per Available Room)
    revpar = adr * (occupancy_rate / 100) if adr else 0
    
    # Direct booking rate
    total_bookings = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
    )
    total_count = total_bookings.scalar() or 0
    
    direct_bookings = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
        .where(Reservation.source.in_([
            BookingSource.DIRECT,
            BookingSource.PHONE,
            BookingSource.WALKIN
        ]))
    )
    direct_count = direct_bookings.scalar() or 0
    
    direct_rate = (direct_count / total_count * 100) if total_count > 0 else 0
    
    # Pending reservations
    pending_result = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.status == ReservationStatus.PENDING)
    )
    pending_count = pending_result.scalar() or 0
    
    # Check-ins today
    checkins_result = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in == today)
        .where(Reservation.status == ReservationStatus.CONFIRMED)
    )
    checkins_today = checkins_result.scalar() or 0
    
    # Check-outs today
    checkouts_result = await db.execute(
        select(func.count(Reservation.id))
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_out == today)
        .where(Reservation.status == ReservationStatus.CHECKED_IN)
    )
    checkouts_today = checkouts_result.scalar() or 0
    
    return DashboardKPIs(
        total_rooms=total_rooms,
        occupied_rooms=occupied_rooms,
        occupancy_rate=round(occupancy_rate, 1),
        average_daily_rate=round(adr, 2),
        revpar=round(revpar, 2),
        total_revenue_today=round(revenue_today, 2),
        total_revenue_month=round(revenue_month, 2),
        direct_booking_rate=round(direct_rate, 1),
        pending_reservations=pending_count,
        check_ins_today=checkins_today,
        check_outs_today=checkouts_today
    )


@router.get("/{hotel_id}/occupancy-trend", response_model=List[OccupancyTrend])
async def get_occupancy_trend(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    days: int = 30
):
    """Get occupancy trend for the last N days."""
    
    # Verify ownership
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
    
    # Get total rooms
    rooms_result = await db.execute(
        select(func.sum(Room.room_count))
        .where(Room.hotel_id == hotel_id)
        .where(Room.is_active == True)
    )
    total_rooms = rooms_result.scalar() or 1
    
    trends = []
    today = date.today()
    
    for i in range(days):
        target_date = today - timedelta(days=days - i - 1)
        
        # Count reservations for this date
        occupied_result = await db.execute(
            select(func.count(Reservation.id))
            .join(Room)
            .where(Room.hotel_id == hotel_id)
            .where(Reservation.check_in <= target_date)
            .where(Reservation.check_out > target_date)
            .where(Reservation.status.in_([
                ReservationStatus.CONFIRMED,
                ReservationStatus.CHECKED_IN,
                ReservationStatus.CHECKED_OUT
            ]))
        )
        occupied = occupied_result.scalar() or 0
        
        # Revenue for this date
        revenue_result = await db.execute(
            select(func.sum(Reservation.room_price_per_night))
            .join(Room)
            .where(Room.hotel_id == hotel_id)
            .where(Reservation.check_in <= target_date)
            .where(Reservation.check_out > target_date)
            .where(Reservation.status != ReservationStatus.CANCELLED)
        )
        revenue = revenue_result.scalar() or 0
        
        trends.append(OccupancyTrend(
            date=target_date,
            occupancy_rate=round((occupied / total_rooms) * 100, 1),
            revenue=round(revenue, 2)
        ))
    
    return trends


@router.get("/{hotel_id}/revenue-by-source", response_model=List[RevenueBySource])
async def get_revenue_by_source(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get revenue breakdown by booking source."""
    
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
    
    # Get revenue by source
    month_start = date.today().replace(day=1)
    
    sources_result = await db.execute(
        select(
            Reservation.source,
            func.sum(Reservation.total_price).label('revenue'),
            func.count(Reservation.id).label('count')
        )
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
        .where(Reservation.status != ReservationStatus.CANCELLED)
        .group_by(Reservation.source)
    )
    
    sources = sources_result.all()
    total_revenue = sum(s.revenue or 0 for s in sources)
    
    return [
        RevenueBySource(
            source=s.source,
            revenue=round(s.revenue or 0, 2),
            count=s.count or 0,
            percentage=round((s.revenue / total_revenue * 100) if total_revenue > 0 else 0, 1)
        )
        for s in sources
    ]
