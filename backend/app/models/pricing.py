"""
Pricing Models - Dynamic pricing and forecasts
"""

from datetime import datetime, date
from sqlalchemy import Float, DateTime, Date, ForeignKey, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING

from ..core.database import Base

if TYPE_CHECKING:
    from .room import Room


class DynamicPrice(Base):
    """Dynamic pricing model for room rates."""
    
    __tablename__ = "dynamic_prices"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Date this price applies to
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    
    # Prices
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    suggested_price: Mapped[float] = mapped_column(Float, nullable=False)
    applied_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Factors
    demand_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)  # 0-1
    occupancy_forecast: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)  # 0-1
    seasonality_factor: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    day_of_week_factor: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    event_factor: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    
    # Status
    is_applied: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Foreign Key
    room_id: Mapped[int] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    room: Mapped["Room"] = relationship("Room", back_populates="dynamic_prices")
    
    @property
    def price_adjustment_percent(self) -> float:
        """Calculate price adjustment percentage."""
        if self.base_price == 0:
            return 0
        return ((self.suggested_price - self.base_price) / self.base_price) * 100
    
    def __repr__(self) -> str:
        return f"<DynamicPrice {self.date} - {self.suggested_price} TND>"


class OccupancyForecast(Base):
    """Occupancy forecast model for predictions."""
    
    __tablename__ = "occupancy_forecasts"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Forecast date
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    
    # Predictions
    predicted_occupancy: Mapped[float] = mapped_column(Float, nullable=False)  # 0-1
    confidence_lower: Mapped[float] = mapped_column(Float, nullable=True)
    confidence_upper: Mapped[float] = mapped_column(Float, nullable=True)
    
    # Actual (filled in after the date)
    actual_occupancy: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Factors used
    is_weekend: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_holiday: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_high_season: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    special_event: Mapped[Optional[str]] = mapped_column(nullable=True)
    
    # Hotel reference
    hotel_id: Mapped[int] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    
    @property
    def forecast_accuracy(self) -> Optional[float]:
        """Calculate forecast accuracy if actual is available."""
        if self.actual_occupancy is None:
            return None
        error = abs(self.actual_occupancy - self.predicted_occupancy)
        return max(0, 1 - error)
    
    def __repr__(self) -> str:
        return f"<OccupancyForecast {self.date} - {self.predicted_occupancy:.1%}>"


class PromotionalOffer(Base):
    """Promotional offers for direct bookings."""
    
    __tablename__ = "promotional_offers"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Offer details
    code: Mapped[str] = mapped_column(nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    
    # Discount
    discount_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    discount_amount: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Validity
    valid_from: Mapped[date] = mapped_column(Date, nullable=False)
    valid_until: Mapped[date] = mapped_column(Date, nullable=False)
    
    # Usage
    max_uses: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_uses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Conditions
    min_nights: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    min_advance_days: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Hotel reference
    hotel_id: Mapped[int] = mapped_column(
        ForeignKey("hotels.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    
    @property
    def is_valid(self) -> bool:
        """Check if offer is still valid."""
        today = date.today()
        if not self.is_active:
            return False
        if today < self.valid_from or today > self.valid_until:
            return False
        if self.max_uses and self.current_uses >= self.max_uses:
            return False
        return True
    
    def __repr__(self) -> str:
        return f"<PromotionalOffer {self.code}>"
