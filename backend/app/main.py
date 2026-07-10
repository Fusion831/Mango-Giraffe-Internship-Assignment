from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager

from app.api.router import api_router
from app.clients.setu import setu_client
from app.db.session import Base, engine, init_db_with_retry


# TEMP DEBUG
import logging
logger = logging.getLogger("app.main")
# TEMP DEBUG


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler that automatically initializes database tables on startup and cleans up clients on shutdown."""
    # TEMP DEBUG
    from app.core.config import settings
    logger.info("========== TEMP DEBUG: CONFIGURATION ==========")
    logger.info(f"SETU_BASE_URL exists: True")
    logger.info(f"SETU_BASE_URL repr: {repr(settings.SETU_BASE_URL)}")
    logger.info(f"SETU_BASE_URL length: {len(settings.SETU_BASE_URL)}")
    
    logger.info("SETU_CLIENT_ID:")
    logger.info(f"Present: {bool(settings.SETU_CLIENT_ID)}")
    logger.info(f"Length: {len(settings.SETU_CLIENT_ID) if settings.SETU_CLIENT_ID else 0}")
    logger.info(f"repr: {repr(settings.SETU_CLIENT_ID)}")
    
    logger.info("SETU_CLIENT_SECRET:")
    logger.info(f"Present: {bool(settings.SETU_CLIENT_SECRET)}")
    logger.info(f"Length: {len(settings.SETU_CLIENT_SECRET) if settings.SETU_CLIENT_SECRET else 0}")
    
    logger.info("SETU_PRODUCT_INSTANCE_ID:")
    logger.info(f"Present: {bool(settings.SETU_PRODUCT_INSTANCE_ID)}")
    logger.info(f"Length: {len(settings.SETU_PRODUCT_INSTANCE_ID) if settings.SETU_PRODUCT_INSTANCE_ID else 0}")
    logger.info(f"repr: {repr(settings.SETU_PRODUCT_INSTANCE_ID)}")
    logger.info("===============================================")
    # TEMP DEBUG

    await init_db_with_retry()
    yield

    await setu_client.client.aclose()


app = FastAPI(
    title="Mango Giraffe Aadhaar eSign Backend",
    description="Backend API for Mango Giraffe SDE Internship Assignment integrating Setu eSign API.",
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
        "https://mango-giraffe-internship-assignment.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router, prefix="/api")


@app.api_route("/", methods=["GET", "HEAD"])
async def root():
    """Root endpoint returning basic information."""
    return {
        "message": "Welcome to Mango Giraffe Aadhaar eSign API",
        "docs": "/docs",
        "health": "/api/health",
    }
