"""
Room Model - Hotel room types
"""

from datetime import datetime
from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING
import enum

from ..core.database import Base

if TYPE_CHECKING:
    from .hotel import Hotel
    from .reservation import Reservation
    from .pricing import DynamicPrice


class RoomType(str, enum.Enum):
    """Room type enumeration."""
    SINGLE = "single"
    DOUBLE = "double"
    TWIN = "twin"
    TRIPLE = "triple"
    SUITE = "suite"
    FAMILY = "family"
    DELUXE = "deluxe"
    PRESIDENTIAL = "presidential"


class Room(Base):
    """Room model representing room types in a hotel."""
    
    __tablename__ = "rooms"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Basic Info
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    room_type: Mapped[RoomType] = mapped_column(
        Enum(RoomType),
        default=RoomType.DOUBLE,
        nullable=False,
        index=True
    )
    description: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # Capacity
    max_occupancy: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    bed_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    room_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)  # Number of this type
    
    # Pricing
    base_price: Mapped[float] = mapped_column(Float, nullable=False)
    min_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Area
    area_sqm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Amenities (JSON array)
    amenities: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Foreign Key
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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    hotel: Mapped["Hotel"] = relationship("Hotel", back_populates="rooms")
    reservations: Mapped[list["Reservation"]] = relationship(
        "Reservation",
        back_populates="room",
        cascade="all, delete-orphan"
    )
    dynamic_prices: Mapped[list["DynamicPrice"]] = relationship(
        "DynamicPrice",
        back_populates="room",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Room {self.name} ({self.room_type.value})>"
