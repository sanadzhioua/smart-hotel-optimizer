"""
Forecasting API Endpoints
"""

from typing import List
from datetime import date
from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.room import Room
from ....models.reservation import Reservation
from ....models.pricing import OccupancyForecast
from ....schemas import ForecastRequest, OccupancyForecastResponse
from ....services.ml import OccupancyForecaster


router = APIRouter(prefix="/forecasting", tags=["Forecasting"])

# Global forecaster instance
forecaster = OccupancyForecaster()


@router.post("/{hotel_id}/generate", response_model=List[OccupancyForecastResponse])
async def generate_forecast(
    hotel_id: int,
    request: ForecastRequest,
    db: DbSession,
    current_user: CurrentUser
):
    """Generate occupancy forecast for a hotel."""
    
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
    
    # Generate forecast
    start_date = date.today()
    forecasts = forecaster.predict(
        start_date=start_date,
        days_ahead=request.days_ahead
    )
    
    # Save forecasts to database
    saved_forecasts = []
    for f in forecasts:
        # Check if forecast already exists for this date
        existing = await db.execute(
            select(OccupancyForecast)
            .where(OccupancyForecast.hotel_id == hotel_id)
            .where(OccupancyForecast.date == f.date)
        )
        existing_forecast = existing.scalar_one_or_none()
        
        if existing_forecast:
            # Update existing
            existing_forecast.predicted_occupancy = f.predicted_occupancy
            existing_forecast.confidence_lower = f.confidence_lower
            existing_forecast.confidence_upper = f.confidence_upper
            existing_forecast.is_weekend = f.is_weekend
            existing_forecast.is_holiday = f.is_holiday
            existing_forecast.is_high_season = f.is_high_season
            existing_forecast.special_event = f.special_event
            saved_forecasts.append(existing_forecast)
        else:
            # Create new
            new_forecast = OccupancyForecast(
                hotel_id=hotel_id,
                date=f.date,
                predicted_occupancy=f.predicted_occupancy,
                confidence_lower=f.confidence_lower,
                confidence_upper=f.confidence_upper,
                is_weekend=f.is_weekend,
                is_holiday=f.is_holiday,
                is_high_season=f.is_high_season,
                special_event=f.special_event
            )
            db.add(new_forecast)
            saved_forecasts.append(new_forecast)
    
    await db.flush()
    
    return saved_forecasts


@router.get("/{hotel_id}", response_model=List[OccupancyForecastResponse])
async def get_forecasts(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    from_date: date = None,
    to_date: date = None
):
    """Get stored forecasts for a hotel."""
    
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
        select(OccupancyForecast)
        .where(OccupancyForecast.hotel_id == hotel_id)
    )
    
    if from_date:
        query = query.where(OccupancyForecast.date >= from_date)
    if to_date:
        query = query.where(OccupancyForecast.date <= to_date)
    
    query = query.order_by(OccupancyForecast.date)
    
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/{hotel_id}/train")
async def train_model(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Train forecasting model with historical data."""
    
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
    
    # Get historical reservations
    from datetime import timedelta
    end_date = date.today()
    start_date = end_date - timedelta(days=365)  # Last year
    
    reservations_result = await db.execute(
        select(Reservation)
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= start_date)
    )
    reservations = reservations_result.scalars().all()
    
    if len(reservations) < 30:
        return {
            "status": "skipped",
            "message": "Pas assez de données historiques (minimum 30 réservations)",
            "reservations_count": len(reservations)
        }
    
    # Prepare training data
    reservation_dicts = [
        {
            'check_in': r.check_in,
            'check_out': r.check_out,
            'room_count': 1
        }
        for r in reservations
    ]
    
    df = forecaster.prepare_training_data(
        reservations=reservation_dicts,
        total_rooms=hotel.total_rooms or 1,
        start_date=start_date,
        end_date=end_date
    )
    
    # Train model
    metrics = forecaster.train(df)
    
    # Save model
    forecaster.save_model()
    
    return {
        "status": "success",
        "message": "Modèle entraîné avec succès",
        "reservations_used": len(reservations),
        "metrics": metrics
    }
