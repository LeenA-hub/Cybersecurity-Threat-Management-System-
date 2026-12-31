
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent, SecurityIncident

router = APIRouter(
    prefix="/dashboard",
    tags=["Security Dashboard"]
)


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):

    total_events = db.query(SecurityEvent).count()
    total_incidents = db.query(SecurityIncident).count()

    critical_events = db.query(SecurityEvent).filter(
        SecurityEvent.severity == "critical"
    ).count()

    high_events = db.query(SecurityEvent).filter(
        SecurityEvent.severity == "high"
    ).count()

    medium_events = db.query(SecurityEvent).filter(
        SecurityEvent.severity == "medium"
    ).count()

    low_events = db.query(SecurityEvent).filter(
        SecurityEvent.severity == "low"
    ).count()

    open_incidents = db.query(SecurityIncident).filter(
        SecurityIncident.status == "open"
    ).count()

    investigating_incidents = db.query(SecurityIncident).filter(
        SecurityIncident.status == "investigating"
    ).count()

    resolved_incidents = db.query(SecurityIncident).filter(
        SecurityIncident.status == "resolved"
    ).count()

    recent_events = (
        db.query(SecurityEvent)
        .order_by(SecurityEvent.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "platform": "WATCHTower",
        "overview": {
            "total_events": total_events,
            "total_incidents": total_incidents
        },
        "event_severity": {
            "critical": critical_events,
            "high": high_events,
            "medium": medium_events,
            "low": low_events
        },
        "incident_status": {
            "open": open_incidents,
            "investigating": investigating_incidents,
            "resolved": resolved_incidents
        },
        "recent_events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "source_ip": event.source_ip,
                "severity": event.severity,
                "created_at": event.created_at
            }
            for event in recent_events
        ]
    }
