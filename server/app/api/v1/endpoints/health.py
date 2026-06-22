# Purpose: Health check endpoint
# Purpose: Health check endpoint
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.db.session import get_db

# Create router instance
router = APIRouter()

@router.get("/health")
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "message": "Service is running"}

@router.get("/health/db")
async def db_health_check(db: Session = Depends(get_db)):
    """Check database connectivity"""
    try:
        # Execute a simple query to test database connection
        result = db.execute(text("SELECT 1")).first()
        if result and result[0] == 1:
            return {
                "status": "healthy",
                "database": "connected",
                "message": "Database connection successful"
            }
        else:
            return {
                "status": "unhealthy",
                "database": "error",
                "message": "Database query failed"
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "error",
            "message": f"Database connection error: {str(e)}"
        }