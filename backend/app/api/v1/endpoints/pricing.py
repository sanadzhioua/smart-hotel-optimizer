"""
Pricing API Endpoints
"""

from typing import List
from datetime import date
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....models.pricing import DynamicPrice, OccupancyForecast
from ....schemas import DynamicPriceResponse, PricingRecommendation
from ....services.ml import pricing_engine, OccupancyForecaster


router = APIRouter(prefix="/pricing", tags=["Pricing"])

forecaster = OccupancyForecaster()


@router.get("/{hotel_id}/recommendations", response_model=List[PricingRecommendation])
async def get_price_recommendations(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    days_ahead: int = 30
):
    """Get pricing recommendations for all rooms."""
    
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
    
    # Get rooms
    rooms_result = await db.execute(
        select(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Room.is_active == True)
    )
    rooms = rooms_result.scalars().all()
    
    if not rooms:
        return []
    
    # Generate forecasts
    start_date = date.today()
    forecasts = forecaster.predict(start_date, days_ahead)
    
    # Prepare room data
    room_dicts = [
        {
            'id': r.id,
            'name': r.name,
            'base_price': r.base_price,
            'min_price': r.min_price,
            'max_price': r.max_price
        }
        for r in rooms
    ]
    
    # Generate recommendations
    recommendations = pricing_engine.generate_recommendations(
        rooms=room_dicts,
        forecasts=forecasts
    )
    
    return [
        PricingRecommendation(
            room_id=r.room_id,
            room_name=r.room_name,
            date=r.date,
            current_price=r.base_price,
            suggested_price=r.suggested_price,
            price_change_percent=r.price_change_percent,
            demand_score=r.demand_score,
            occupancy_forecast=r.occupancy_forecast,
            reason=r.reason
        )
        for r in recommendations
    ]


@router.post("/{hotel_id}/apply")
async def apply_pricing(
    hotel_id: int,
    room_id: int,
    target_date: date,
    price: float,
    db: DbSession,
    current_user: CurrentUser
):
    """Apply a specific price for a room on a date."""
    
    # Verify ownership
    result = await db.execute(
        select(Room)
        .join(Hotel)
        .where(Room.id == room_id)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    room = result.scalar_one_or_none()
    
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chambre non trouvée"
        )
    
    # Check if dynamic price exists
    existing = await db.execute(
        select(DynamicPrice)
        .where(DynamicPrice.room_id == room_id)
        .where(DynamicPrice.date == target_date)
    )
    dynamic_price = existing.scalar_one_or_none()
    
    if dynamic_price:
        dynamic_price.applied_price = price
        dynamic_price.is_applied = True
    else:
        # Create new dynamic price
        dynamic_price = DynamicPrice(
            room_id=room_id,
            date=target_date,
            base_price=room.base_price,
            suggested_price=price,
            applied_price=price,
            is_applied=True
        )
        db.add(dynamic_price)
    
    await db.flush()
    
    return {
        "status": "success",
        "message": f"Prix appliqué: {price} TND pour {target_date}",
        "room_id": room_id,
        "date": target_date,
        "price": price
    }


@router.get("/{hotel_id}/history", response_model=List[DynamicPriceResponse])
async def get_pricing_history(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    room_id: int = None,
    from_date: date = None,
    to_date: date = None
):
    """Get pricing history for hotel rooms."""
    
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
        select(DynamicPrice)
        .join(Room)
        .where(Room.hotel_id == hotel_id)
    )
    
    if room_id:
        query = query.where(DynamicPrice.room_id == room_id)
    if from_date:
        query = query.where(DynamicPrice.date >= from_date)
    if to_date:
        query = query.where(DynamicPrice.date <= to_date)
    
    query = query.order_by(DynamicPrice.date.desc())
    
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/{hotel_id}/auto-apply")
async def auto_apply_recommendations(
    hotel_id: int,
    days_ahead: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Automatically apply all pricing recommendations."""
    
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
    
    # Get rooms
    rooms_result = await db.execute(
        select(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Room.is_active == True)
    )
    rooms = rooms_result.scalars().all()
    
    if not rooms:
        return {"status": "skipped", "message": "Aucune chambre trouvée"}
    
    # Generate forecasts
    start_date = date.today()
    forecasts = forecaster.predict(start_date, days_ahead)
    
    # Apply pricing for each room and date
    applied_count = 0
    
    for room in rooms:
        for forecast in forecasts:
            suggested, factors, reason = pricing_engine.calculate_optimal_price(
                base_price=room.base_price,
                min_price=room.min_price,
                max_price=room.max_price,
                forecast=forecast
            )
            
            # Check if exists
            existing = await db.execute(
                select(DynamicPrice)
                .where(DynamicPrice.room_id == room.id)
                .where(DynamicPrice.date == forecast.date)
            )
            dynamic_price = existing.scalar_one_or_none()
            
            if dynamic_price:
                dynamic_price.suggested_price = suggested
                dynamic_price.applied_price = suggested
                dynamic_price.demand_score = forecast.predicted_occupancy
                dynamic_price.occupancy_forecast = forecast.predicted_occupancy
                dynamic_price.is_applied = True
            else:
                dynamic_price = DynamicPrice(
                    room_id=room.id,
                    date=forecast.date,
                    base_price=room.base_price,
                    suggested_price=suggested,
                    applied_price=suggested,
                    demand_score=forecast.predicted_occupancy,
                    occupancy_forecast=forecast.predicted_occupancy,
                    is_applied=True
                )
                db.add(dynamic_price)
            
            applied_count += 1
    
    await db.flush()
    
    return {
        "status": "success",
        "message": f"Tarification appliquée automatiquement",
        "rooms_count": len(rooms),
        "days_count": days_ahead,
        "prices_applied": applied_count
    }
