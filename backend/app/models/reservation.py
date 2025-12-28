"""
Reservation Model - Hotel bookings
"""

from datetime import datetime, date
from sqlalchemy import String, Float, DateTime, Date, ForeignKey, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING
import enum

from ..core.database import Base

if TYPE_CHECKING:
    from .room import Room


class ReservationStatus(str, enum.Enum):
    """Reservation status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    CHECKED_OUT = "checked_out"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class BookingSource(str, enum.Enum):
    """Booking source enumeration."""
    DIRECT = "direct"
    BOOKING = "booking"
    EXPEDIA = "expedia"
    AIRBNB = "airbnb"
    TRIPADVISOR = "tripadvisor"
    PHONE = "phone"
    WALKIN = "walkin"
    OTHER = "other"


class Reservation(Base):
    """Reservation model for hotel bookings."""
    
    __tablename__ = "reservations"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    
    # Guest Info
    guest_name: Mapped[str] = mapped_column(String(200), nullable=False)
    guest_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    guest_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    guest_country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    adults: Mapped[int] = mapped_column(default=2, nullable=False)
    children: Mapped[int] = mapped_column(default=0, nullable=False)
    
    # Dates
    check_in: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    check_out: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    
    # Pricing
    room_price_per_night: Mapped[float] = mapped_column(Float, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    discount_applied: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    commission: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # OTA commission
    
    # Status & Source
    status: Mapped[ReservationStatus] = mapped_column(
        Enum(ReservationStatus),
        default=ReservationStatus.PENDING,
        nullable=False,
        index=True
    )
    source: Mapped[BookingSource] = mapped_column(
        Enum(BookingSource),
        default=BookingSource.DIRECT,
        nullable=False,
        index=True
    )
    
    # Notes
    special_requests: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    internal_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Promo Code
    promo_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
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
    room: Mapped["Room"] = relationship("Room", back_populates="reservations")
    
    @property
    def nights(self) -> int:
        """Calculate number of nights."""
        return (self.check_out - self.check_in).days
    
    @property
    def is_direct_booking(self) -> bool:
        """Check if booking is direct (no OTA)."""
        return self.source in [BookingSource.DIRECT, BookingSource.PHONE, BookingSource.WALKIN]
    
    def __repr__(self) -> str:
        return f"<Reservation {self.guest_name} ({self.check_in} - {self.check_out})>"
