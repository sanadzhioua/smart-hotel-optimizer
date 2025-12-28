"""
Anti-OTA Module API Endpoints - Promotional Offers and QR Codes
"""

from typing import List
from datetime import date
from io import BytesIO
import base64

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select

from ...deps import DbSession, CurrentUser
from ....models.hotel import Hotel
from ....models.pricing import PromotionalOffer
from ....schemas import PromoOfferCreate, PromoOfferResponse

try:
    import qrcode
    HAS_QRCODE = True
except ImportError:
    HAS_QRCODE = False


router = APIRouter(prefix="/anti-ota", tags=["Anti-OTA"])


@router.get("/{hotel_id}/offers", response_model=List[PromoOfferResponse])
async def list_offers(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser,
    active_only: bool = True
):
    """List promotional offers for a hotel."""
    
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
    
    query = select(PromotionalOffer).where(PromotionalOffer.hotel_id == hotel_id)
    
    if active_only:
        query = query.where(PromotionalOffer.is_active == True)
    
    result = await db.execute(query.order_by(PromotionalOffer.valid_from.desc()))
    return result.scalars().all()


@router.post("/{hotel_id}/offers", response_model=PromoOfferResponse, status_code=status.HTTP_201_CREATED)
async def create_offer(
    hotel_id: int,
    offer_data: PromoOfferCreate,
    db: DbSession,
    current_user: CurrentUser
):
    """Create a new promotional offer."""
    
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
    
    # Check if code already exists
    existing = await db.execute(
        select(PromotionalOffer)
        .where(PromotionalOffer.code == offer_data.code.upper())
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ce code promo existe déjà"
        )
    
    # Validate discount
    if not offer_data.discount_percent and not offer_data.discount_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Spécifiez une réduction en pourcentage ou en montant"
        )
    
    offer = PromotionalOffer(
        code=offer_data.code.upper(),
        name=offer_data.name,
        description=offer_data.description,
        discount_percent=offer_data.discount_percent,
        discount_amount=offer_data.discount_amount,
        valid_from=offer_data.valid_from,
        valid_until=offer_data.valid_until,
        max_uses=offer_data.max_uses,
        min_nights=offer_data.min_nights,
        min_advance_days=offer_data.min_advance_days,
        hotel_id=hotel_id
    )
    
    db.add(offer)
    await db.flush()
    await db.refresh(offer)
    
    return offer


@router.get("/{hotel_id}/offers/{offer_id}/qr")
async def get_offer_qr_code(
    hotel_id: int,
    offer_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Generate QR code for a promotional offer."""
    
    if not HAS_QRCODE:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail="QR code generation not available"
        )
    
    # Verify ownership and get offer
    result = await db.execute(
        select(PromotionalOffer)
        .join(Hotel)
        .where(PromotionalOffer.id == offer_id)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre non trouvée"
        )
    
    # Generate QR code content
    # This could be a URL to the booking page with the promo code
    qr_content = f"PROMO:{offer.code}|{offer.name}|"
    if offer.discount_percent:
        qr_content += f"{offer.discount_percent}%"
    else:
        qr_content += f"{offer.discount_amount} TND"
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_content)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to bytes
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return StreamingResponse(
        buffer,
        media_type="image/png",
        headers={
            "Content-Disposition": f"inline; filename=promo_{offer.code}.png"
        }
    )


@router.put("/{hotel_id}/offers/{offer_id}/toggle")
async def toggle_offer(
    hotel_id: int,
    offer_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Toggle offer active status."""
    
    result = await db.execute(
        select(PromotionalOffer)
        .join(Hotel)
        .where(PromotionalOffer.id == offer_id)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre non trouvée"
        )
    
    offer.is_active = not offer.is_active
    await db.flush()
    
    return {
        "status": "success",
        "is_active": offer.is_active,
        "message": "Offre activée" if offer.is_active else "Offre désactivée"
    }


@router.delete("/{hotel_id}/offers/{offer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_offer(
    hotel_id: int,
    offer_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Delete a promotional offer."""
    
    result = await db.execute(
        select(PromotionalOffer)
        .join(Hotel)
        .where(PromotionalOffer.id == offer_id)
        .where(Hotel.id == hotel_id)
        .where(Hotel.owner_id == current_user.id)
    )
    offer = result.scalar_one_or_none()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offre non trouvée"
        )
    
    await db.delete(offer)


@router.get("/{hotel_id}/stats")
async def get_ota_stats(
    hotel_id: int,
    db: DbSession,
    current_user: CurrentUser
):
    """Get direct vs OTA booking statistics."""
    from sqlalchemy import func
    from ....models.reservation import Reservation, BookingSource
    from ....models.room import Room
    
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
    
    # Get booking counts by source
    month_start = date.today().replace(day=1)
    
    stats_result = await db.execute(
        select(
            Reservation.source,
            func.count(Reservation.id).label('count'),
            func.sum(Reservation.total_price).label('revenue'),
            func.sum(Reservation.commission).label('commission')
        )
        .join(Room)
        .where(Room.hotel_id == hotel_id)
        .where(Reservation.check_in >= month_start)
        .group_by(Reservation.source)
    )
    
    stats = stats_result.all()
    
    direct_sources = [BookingSource.DIRECT, BookingSource.PHONE, BookingSource.WALKIN]
    
    direct_count = sum(s.count for s in stats if s.source in direct_sources)
    direct_revenue = sum(s.revenue or 0 for s in stats if s.source in direct_sources)
    
    ota_count = sum(s.count for s in stats if s.source not in direct_sources)
    ota_revenue = sum(s.revenue or 0 for s in stats if s.source not in direct_sources)
    ota_commission = sum(s.commission or 0 for s in stats if s.source not in direct_sources)
    
    total = direct_count + ota_count
    
    return {
        "period": "Ce mois",
        "direct_bookings": {
            "count": direct_count,
            "revenue": round(direct_revenue, 2),
            "percentage": round((direct_count / total * 100) if total > 0 else 0, 1)
        },
        "ota_bookings": {
            "count": ota_count,
            "revenue": round(ota_revenue, 2),
            "commission_paid": round(ota_commission, 2),
            "percentage": round((ota_count / total * 100) if total > 0 else 0, 1)
        },
        "savings_potential": round(ota_commission, 2),
        "recommendation": "Augmentez vos réservations directes pour économiser sur les commissions OTA"
    }
