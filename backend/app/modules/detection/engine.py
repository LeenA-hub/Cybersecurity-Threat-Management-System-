
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.database.models import SecurityEvent, SecurityIncident


def analyze_event(event_id: int, db: Session):

    event = db.query(SecurityEvent).filter(
        SecurityEvent.id == event_id
    ).first()

    if event is None:
        return None

    findings = []
    now = datetime.utcnow()

    # Rule 1: Repeated failed login attempts
    if event.source_ip:
        recent_events = db.query(SecurityEvent).filter(
            SecurityEvent.source_ip == event.source_ip,
            SecurityEvent.created_at >= now - timedelta(minutes=10)
        ).all()

        failed_logins = [
            item for item in recent_events
            if "failed_login" in item.event_type.lower()
        ]

        if len(failed_logins) >= 5:
            findings.append({
                "rule": "REPEATED_FAILED_LOGINS",
                "severity": "high",
                "description": (
                    f"{len(failed_logins)} failed login events "
                    f"detected from {event.source_ip} "
                    "within 10 minutes."
                )
            })

    # Rule 2: Port scanning indicators
    if event.source_ip:
        recent_events = db.query(SecurityEvent).filter(
            SecurityEvent.source_ip == event.source_ip,
            SecurityEvent.created_at >= now - timedelta(minutes=5)
        ).all()

        ports = {
            item.destination_port
            for item in recent_events
            if item.destination_port is not None
        }

        if len(ports) >= 10:
            findings.append({
                "rule": "PORT_SCAN_INDICATOR",
                "severity": "high",
                "description": (
                    f"One source contacted {len(ports)} "
                    "different destination ports within 5 minutes."
                )
            })

    # Rule 3: High-severity event
    if event.severity.lower() in ["high", "critical"]:
        findings.append({
            "rule": "HIGH_SEVERITY_EVENT",
            "severity": event.severity.lower(),
            "description": (
                f"Event {event.id} has severity "
                f"{event.severity}."
            )
        })

    # Create incidents for new findings
    for finding in findings:

        existing = db.query(SecurityIncident).filter(
            SecurityIncident.event_id == event.id,
            SecurityIncident.title == finding["rule"]
        ).first()

        if existing is None:
            incident = SecurityIncident(
                title=finding["rule"],
                description=finding["description"],
                severity=finding["severity"],
                status="open",
                event_id=event.id
            )

            db.add(incident)

    db.commit()

    return {
        "event_id": event.id,
        "findings_count": len(findings),
        "findings": findings
    }
