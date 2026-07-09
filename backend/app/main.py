from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager

from app.api.router import api_router
from app.clients.setu import setu_client
from app.db.session import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler that automatically initializes database tables on startup and cleans up clients on shutdown."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup client connections on shutdown
    await setu_client.client.aclose()


app = FastAPI(
    title="Mango Giraffe Aadhaar eSign Backend",
    description="Backend API for Mango Giraffe SDE Internship Assignment integrating Setu eSign API.",
    version="0.1.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint returning basic information."""
    return {
        "message": "Welcome to Mango Giraffe Aadhaar eSign API",
        "docs": "/docs",
        "health": "/api/health",
    }
