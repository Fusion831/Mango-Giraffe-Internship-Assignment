import asyncio
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from app.api.router import api_router
from app.core.config import settings

app = FastAPI(
    title="Mango Giraffe Aadhaar eSign Backend",
    description="Backend API for Mango Giraffe SDE Internship Assignment integrating Setu eSign API.",
    version="0.1.0",
    docs_url="/docs" if settings.ENV != "production" else None,
    redoc_url="/redoc" if settings.ENV != "production" else None,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint returning basic information."""
    return {
        "message": "Welcome to Mango Giraffe Aadhaar eSign API",
        "docs": "/docs" if settings.ENV != "production" else None,
        "health": "/api/health",
    }
