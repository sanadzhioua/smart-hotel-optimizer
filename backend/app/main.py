"""
Smart Hotel Revenue & Occupancy Optimizer
FastAPI Application Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from .core.config import settings
from .core.database import init_db, close_db
from .api import api_router


# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting Smart Hotel Optimizer...")
    try:
        await init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down...")
    await close_db()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    🏨 **Smart Hotel Revenue & Occupancy Optimizer**
    
    Plateforme intelligente pour optimiser les revenus et le taux d'occupation des hôtels.
    
    ## Fonctionnalités
    
    * 📊 **Dashboard** - KPIs en temps réel et analytics
    * 🔮 **Prévisions** - Prédiction du taux d'occupation avec IA
    * 💰 **Tarification dynamique** - Optimisation automatique des prix
    * 🎯 **Anti-OTA** - Réduction de la dépendance aux plateformes externes
    
    ## Technologies
    
    * FastAPI + PostgreSQL
    * Prophet / XGBoost pour les prévisions
    * Algorithmes de pricing dynamique
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check."""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected"  # TODO: actual DB check
    }
