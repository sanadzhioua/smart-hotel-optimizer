"""API v1 Router Configuration."""

from fastapi import APIRouter

from .endpoints import (
    auth_router,
    hotels_router,
    rooms_router,
    reservations_router,
    forecasting_router,
    pricing_router,
    dashboard_router,
    anti_ota_router,
)


api_router = APIRouter(prefix="/api/v1")

# Include all routers
api_router.include_router(auth_router)
api_router.include_router(hotels_router)
api_router.include_router(rooms_router)
api_router.include_router(reservations_router)
api_router.include_router(forecasting_router)
api_router.include_router(pricing_router)
api_router.include_router(dashboard_router)
api_router.include_router(anti_ota_router)
