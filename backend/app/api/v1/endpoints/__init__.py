"""Endpoints package exports."""

from .auth import router as auth_router
from .hotels import router as hotels_router
from .rooms import router as rooms_router
from .reservations import router as reservations_router
from .forecasting import router as forecasting_router
from .pricing import router as pricing_router
from .dashboard import router as dashboard_router
from .anti_ota import router as anti_ota_router

__all__ = [
    "auth_router",
    "hotels_router",
    "rooms_router",
    "reservations_router",
    "forecasting_router",
    "pricing_router",
    "dashboard_router",
    "anti_ota_router",
]
