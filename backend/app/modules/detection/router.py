
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.modules.detection.engine import analyze_event

router = APIRouter(
    prefix="/detection",
    tags=["Threat Detection"]
)


@router.post("/analyze/{event_id}")
def detect_threats(
    event_id: int,
    db: Session = Depends(get_db)
):
    result = analyze_event(event_id, db)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Security event not found"
        )

    return result
