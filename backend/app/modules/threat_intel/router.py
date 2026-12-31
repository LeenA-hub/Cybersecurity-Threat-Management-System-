
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import SecurityEvent

router = APIRouter(
    prefix="/threat-intel",
    tags=["Threat Intelligence"]
)

# Local reference catalogue.
# Technique IDs and names are based on MITRE ATT&CK.
TECHNIQUES = {
    "failed_login": {
        "technique_id": "T1110",
        "technique_name": "Brute Force",
        "tactic": "Credential Access",
        "description": "Repeated failed authentication attempts may indicate password-guessing activity."
    },
    "port_scan": {
        "technique_id": "T1046",
        "technique_name": "Network Service Discovery",
        "tactic": "Discovery",
        "description": "Connections to multiple destination ports may indicate network service discovery."
    },
    "suspicious_connection": {
        "technique_id": "T1071",
        "technique_name": "Application Layer Protocol",
        "tactic": "Command and Control",
        "description": "Some suspicious application-layer communications may be associated with command and control."
    }
}


def map_event(event_type: str):
    normalized = event_type.lower()

    if "failed_login" in normalized:
        return TECHNIQUES["failed_login"]

    if "port_scan" in normalized or "portscan" in normalized:
        return TECHNIQUES["port_scan"]

    if "suspicious_connection" in normalized:
        return TECHNIQUES["suspicious_connection"]

    return None


@router.get("/techniques")
def get_techniques():
    return {
        "catalogue": "MITRE ATT&CK reference mappings",
        "techniques": TECHNIQUES
    }


@router.get("/events/{event_id}")
def get_event_intelligence(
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

    mapping = map_event(event.event_type)

    return {
        "event_id": event.id,
        "event_type": event.event_type,
        "severity": event.severity,
        "source_ip": event.source_ip,
        "matched_technique": mapping,
        "mapping_status": "matched" if mapping else "no_mapping_available",
        "analysis_type": "Local reference catalogue"
    }
