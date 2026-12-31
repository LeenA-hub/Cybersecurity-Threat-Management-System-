
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.modules.ai_analyst.engine import investigate_event

router = APIRouter(
    prefix="/analyst",
    tags=["AI Security Analyst"]
)


@router.post("/investigate/{event_id}")
def investigate(event_id: int, db: Session = Depends(get_db)):

    try:
        result = investigate_event(event_id, db)

        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Security event not found"
            )

        return result

    except HTTPException:
        raise

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )
