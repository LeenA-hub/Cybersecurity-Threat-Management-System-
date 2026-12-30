
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent

router = APIRouter(
    prefix="/events",
    tags=["Security Events"]
)


@router.post("/")
def create_event(
    event: dict,
    db: Session = Depends(get_db)
):
    new_event = SecurityEvent(
        source=event["source"],
        event_type=event["event_type"],
        severity=event["severity"],
        description=event["description"]
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "message": "Security event created successfully",
        "event_id": new_event.id
    }
