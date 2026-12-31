
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent, SecurityIncident
from app.schemas.incident import (
    IncidentResponse,
    IncidentStatusUpdate
)

router = APIRouter(
    prefix="/incidents",
    tags=["Incident Management"]
)


# Get all incidents
@router.get("/", response_model=list[IncidentResponse])
def get_incidents(db: Session = Depends(get_db)):
    return (
        db.query(SecurityIncident)
        .order_by(SecurityIncident.created_at.desc())
        .all()
    )


# Get one incident
@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(SecurityIncident).filter(
        SecurityIncident.id == incident_id
    ).first()

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    return incident


# Create an incident from a security event
@router.post(
    "/from-event/{event_id}",
    response_model=IncidentResponse,
    status_code=201
)
def create_incident_from_event(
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

    # Prevent duplicate incidents for the same event
    existing = db.query(SecurityIncident).filter(
        SecurityIncident.event_id == event_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An incident already exists for this event"
        )

    incident = SecurityIncident(
        title=f"Investigation: {event.event_type}",
        description=(
            f"Incident created from security event {event.id}. "
            f"Source IP: {event.source_ip or 'Unknown'}. "
            f"Event description: {event.description or 'Not provided'}"
        ),
        severity=event.severity,
        status="open",
        event_id=event.id
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return incident


# Update incident status
@router.patch(
    "/{incident_id}/status",
    response_model=IncidentResponse
)
def update_incident_status(
    incident_id: int,
    update: IncidentStatusUpdate,
    db: Session = Depends(get_db)
):
    incident = db.query(SecurityIncident).filter(
        SecurityIncident.id == incident_id
    ).first()

    if incident is None:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    incident.status = update.status

    db.commit()
    db.refresh(incident)

    return incident

