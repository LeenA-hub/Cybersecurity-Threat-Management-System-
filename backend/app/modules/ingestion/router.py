
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent
from app.schemas.event import (
    SecurityEventCreate,
    SecurityEventResponse
)

router = APIRouter(
    prefix="/events",
    tags=["Security Events"]
)


# Create a security event
@router.post("/", response_model=SecurityEventResponse, status_code=201)
def create_event(
    event: SecurityEventCreate,
    db: Session = Depends(get_db)
):
    new_event = SecurityEvent(**event.model_dump())

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return new_event


# Retrieve all security events
@router.get("/", response_model=list[SecurityEventResponse])
def get_events(db: Session = Depends(get_db)):
    return (
        db.query(SecurityEvent)
        .order_by(SecurityEvent.created_at.desc())
        .all()
    )


# Retrieve one event by ID
@router.get("/{event_id}", response_model=SecurityEventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(SecurityEvent).filter(
        SecurityEvent.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Security event not found"
        )

    return event
