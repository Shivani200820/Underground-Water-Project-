
from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import check_database_connection

from app.routers.auth import router as auth_router
from app.routers.complaints import router as complaints_router
from app.routers.devices import router as devices_router
from app.routers.iot import router as iot_router
from app.routers.leakage import router as leakage_router
from app.routers.control import router as control_router
from app.routers.road_inspection import router as road_inspection_router
from app.routers.dashboard import router as dashboard_router
from app.routers.reports import router as reports_router

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Backend API for Civic AI - "
        "Civic Problem Detection and Management System."
    ),
    version="1.0.0",
    debug=settings.APP_DEBUG
)


# Register all API routers
app.include_router(auth_router)
app.include_router(complaints_router)
app.include_router(devices_router)
app.include_router(iot_router)
app.include_router(leakage_router)
app.include_router(control_router)
app.include_router(road_inspection_router)
app.include_router(dashboard_router)
app.include_router(reports_router)

@app.get("/")
def root():

    return {
        "success": True,
        "message": "Welcome to Civic AI Backend",
        "application": settings.APP_NAME,
        "environment": settings.APP_ENV
    }


@app.get("/health")
def health_check():

    return {
        "success": True,
        "status": "running",
        "message": "Civic AI Backend is working"
    }


@app.get("/health/db")
def database_health_check():

    try:

        is_connected = check_database_connection()

        if is_connected:

            return {
                "success": True,
                "database": "connected",
                "message": "MySQL connection successful"
            }

        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to MySQL database"
        )
