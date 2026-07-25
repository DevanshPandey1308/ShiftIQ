from datetime import datetime, timezone

from sqlalchemy import text
from sqlalchemy.orm import Session


def get_health_status(db: Session):
    try:
        # Check database connection
        db.execute(text("SELECT 1"))
        database_status = "connected"

    except Exception:
        database_status = "disconnected"

    return {
        "status": "healthy" if database_status == "connected" else "unhealthy",
        "service": "ShiftIQ API",
        "version": "1.0.0",
        "database": database_status,
        "timestamp": datetime.now(timezone.utc)
    }