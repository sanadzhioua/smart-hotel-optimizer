"""
Pydantic Schemas for API validation
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict

from ..models.user import UserRole
from ..models.room import RoomType
from ..models.reservation import ReservationStatus, BookingSource


# ============ User Schemas ============

class UserBase(BaseModel):
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = None


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    role: UserRole
    is_active: bool
    is_verified: bool
    created_at: datetime


# ============ Hotel Schemas ============

class HotelBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    stars: int = Field(default=3, ge=1, le=5)
    address: str = Field(..., min_length=1, max_length=300)
    city: str = Field(..., min_length=1, max_length=100)
    postal_code: Optional[str] = None
    country: str = "Tunisie"
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    website: Optional[str] = None


class HotelCreate(HotelBase):
    pass


class HotelUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    stars: Optional[int] = Field(None, ge=1, le=5)
    address: Optional[str] = None
    city: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None


class HotelResponse(HotelBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    total_rooms: int
    is_active: bool
    owner_id: int
    created_at: datetime
    updated_at: datetime


class HotelWithStats(HotelResponse):
    current_occupancy: float = 0.0
    average_daily_rate: float = 0.0
    revpar: float = 0.0


# ============ Room Schemas ============

class RoomBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    room_type: RoomType = RoomType.DOUBLE
    description: Optional[str] = None
    max_occupancy: int = Field(default=2, ge=1, le=10)
    bed_count: int = Field(default=1, ge=1, le=5)
    room_count: int = Field(default=1, ge=1)
    base_price: float = Field(..., gt=0)
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    area_sqm: Optional[float] = None
    amenities: Optional[dict] = None


class RoomCreate(RoomBase):
    hotel_id: int


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    room_type: Optional[RoomType] = None
    description: Optional[str] = None
    base_price: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    room_count: Optional[int] = None
    amenities: Optional[dict] = None
    is_active: Optional[bool] = None


class RoomResponse(RoomBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    hotel_id: int
    is_active: bool
    created_at: datetime


# ============ Reservation Schemas ============

class ReservationBase(BaseModel):
    guest_name: str = Field(..., min_length=1, max_length=200)
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = None
    guest_country: Optional[str] = None
    adults: int = Field(default=2, ge=1, le=10)
    children: int = Field(default=0, ge=0, le=10)
    check_in: date
    check_out: date
    special_requests: Optional[str] = None


class ReservationCreate(ReservationBase):
    room_id: int
    source: BookingSource = BookingSource.DIRECT
    promo_code: Optional[str] = None


class ReservationUpdate(BaseModel):
    status: Optional[ReservationStatus] = None
    special_requests: Optional[str] = None
    internal_notes: Optional[str] = None


class ReservationResponse(ReservationBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    room_id: int
    room_price_per_night: float
    total_price: float
    discount_applied: Optional[float]
    commission: Optional[float]
    status: ReservationStatus
    source: BookingSource
    promo_code: Optional[str]
    created_at: datetime


# ============ Pricing Schemas ============

class DynamicPriceBase(BaseModel):
    date: date
    suggested_price: float
    demand_score: float = Field(default=0.5, ge=0, le=1)
    occupancy_forecast: float = Field(default=0.5, ge=0, le=1)


class DynamicPriceCreate(DynamicPriceBase):
    room_id: int
    base_price: float


class DynamicPriceResponse(DynamicPriceBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    room_id: int
    base_price: float
    applied_price: Optional[float]
    is_applied: bool
    seasonality_factor: float
    day_of_week_factor: float
    event_factor: float
    created_at: datetime


class PricingRecommendation(BaseModel):
    room_id: int
    room_name: str
    date: date
    current_price: float
    suggested_price: float
    price_change_percent: float
    demand_score: float
    occupancy_forecast: float
    reason: str


# ============ Forecast Schemas ============

class OccupancyForecastResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    date: date
    predicted_occupancy: float
    confidence_lower: Optional[float]
    confidence_upper: Optional[float]
    actual_occupancy: Optional[float]
    is_weekend: bool
    is_holiday: bool
    is_high_season: bool
    special_event: Optional[str]


class ForecastRequest(BaseModel):
    hotel_id: int
    days_ahead: int = Field(default=30, ge=1, le=365)


# ============ Promo Schemas ============

class PromoOfferCreate(BaseModel):
    code: str = Field(..., min_length=3, max_length=20)
    name: str
    description: Optional[str] = None
    discount_percent: Optional[float] = Field(None, ge=0, le=100)
    discount_amount: Optional[float] = Field(None, ge=0)
    valid_from: date
    valid_until: date
    max_uses: Optional[int] = Field(None, ge=1)
    min_nights: int = Field(default=1, ge=1)
    min_advance_days: int = Field(default=0, ge=0)
    hotel_id: int


class PromoOfferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    code: str
    name: str
    description: Optional[str]
    discount_percent: Optional[float]
    discount_amount: Optional[float]
    valid_from: date
    valid_until: date
    max_uses: Optional[int]
    current_uses: int
    min_nights: int
    is_active: bool
    hotel_id: int
    created_at: datetime


# ============ Dashboard Schemas ============

class DashboardKPIs(BaseModel):
    total_rooms: int
    occupied_rooms: int
    occupancy_rate: float
    average_daily_rate: float
    revpar: float
    total_revenue_today: float
    total_revenue_month: float
    direct_booking_rate: float
    pending_reservations: int
    check_ins_today: int
    check_outs_today: int


class OccupancyTrend(BaseModel):
    date: date
    occupancy_rate: float
    revenue: float


class RevenueBySource(BaseModel):
    source: BookingSource
    revenue: float
    count: int
    percentage: float


# ============ Auth Schemas ============

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str
