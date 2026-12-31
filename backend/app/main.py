
from fastapi import FastAPI

from app.database.connection import engine, Base
from app.database import models

from app.modules.ingestion.router import router as ingestion_router
from app.modules.detection.router import router as detection_router
from app.modules.ml_engine.router import router as ml_router
from app.modules.ai_analyst.router import router as analyst_router
from app.modules.incidents.router import router as incidents_router

app = FastAPI(
    title="WATCHTower",
    description="AI-Powered Security Operations Platform",
    version="1.0.0",
)

# Register API routers
app.include_router(ingestion_router)
app.include_router(detection_router)
app.include_router(ml_router)
app.include_router(analyst_router)
app.include_router(incidents_router)
# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "Welcome to WATCHTower",
        "status": "operational"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "WATCHTower"
    }
