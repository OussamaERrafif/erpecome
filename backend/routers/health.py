from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
import platform
import sys
from dependencies import get_database

router = APIRouter()


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint
    Returns a simple status indicating the service is running
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "E-commerce API"
    }


@router.get("/status")
async def detailed_status(db: Session = Depends(get_database)):
    """
    Detailed status endpoint with system and database information
    Useful for monitoring and debugging
    """
    # Check database connectivity
    db_status = "healthy"
    db_error = None
    try:
        # Execute a simple query to check DB connection
        db.execute(text("SELECT 1"))
        db.commit()
    except Exception as e:
        db_status = "unhealthy"
        db_error = str(e)
    
    # System information
    status_info = {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "E-commerce API",
        "version": "1.0.0",  # Update with your actual version
        "components": {
            "database": {
                "status": db_status,
                "error": db_error
            },
            "api": {
                "status": "healthy"
            }
        },
        "system": {
            "python_version": sys.version.split()[0],
            "platform": platform.system(),
            "platform_release": platform.release(),
        }
    }
    
    return status_info


@router.get("/ping")
async def ping():
    """
    Simple ping endpoint for quick availability checks
    """
    return {"ping": "pong"}
