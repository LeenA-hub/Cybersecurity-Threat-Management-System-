
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent
from app.modules.ml_engine.detector import analyze_network_event


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


@router.post("/analyze/{event_id}")
def analyze_event(
    event_id: int,
    db: Session = Depends(get_db)
):

    event = db.query(SecurityEvent).filter(
        SecurityEvent.id == event_id
    ).first()

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Security event not found"
        )

    try:
        return analyze_network_event(event)

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
