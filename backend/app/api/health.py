from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.session import get_db
from app.config import settings

router = APIRouter()

@router.get("/health", status_code=200)
def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint to verify API operation and database connectivity.
    """
    db_status = "unconfigured"
    try:
        # Perform a basic query to test database connection
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {str(e)}"
        # Return HTTP 503 Service Unavailable if database connection fails
        raise HTTPException(
            status_code=503,
            detail={"status": "error", "database": db_status, "project": settings.PROJECT_NAME}
        )

    return {
        "status": "ok",
        "database": db_status,
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION
    }
