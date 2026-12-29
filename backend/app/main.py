
from fastapi import FastAPI

from app.database.connection import engine, Base
from app.database import models

app = FastAPI(
    title="SentinelAI",
    description="AI-Powered Security Operations Platform",
    version="1.0.0"
)

# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "Welcome to SentinelAI",
        "status": "operational"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SentinelAI"
    }
