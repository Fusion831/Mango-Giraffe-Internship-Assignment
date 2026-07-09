from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

router = APIRouter()


@router.get("/health", tags=["system"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """Health check endpoint that verifies API and database connectivity."""
    db_status = "unhealthy"
    try:
        await db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception:
        # Database connectivity failed
        pass

    return {
        "status": "ok" if db_status == "healthy" else "degraded",
        "database": db_status,
    }
