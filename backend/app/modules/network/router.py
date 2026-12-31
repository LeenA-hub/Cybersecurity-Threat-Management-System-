
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.connection import get_db
from app.database.models import SecurityEvent

router = APIRouter(
    prefix="/network",
    tags=["Network Analysis"]
)


@router.get("/summary")
def network_summary(db: Session = Depends(get_db)):
    total_connections = db.query(SecurityEvent).filter(
        SecurityEvent.source_ip.isnot(None)
    ).count()

    protocols = (
        db.query(
            SecurityEvent.protocol,
            func.count(SecurityEvent.id).label("count")
        )
        .group_by(SecurityEvent.protocol)
        .all()
    )

    top_sources = (
        db.query(
            SecurityEvent.source_ip,
            func.count(SecurityEvent.id).label("event_count")
        )
        .filter(SecurityEvent.source_ip.isnot(None))
        .group_by(SecurityEvent.source_ip)
        .order_by(func.count(SecurityEvent.id).desc())
        .limit(5)
        .all()
    )

    top_destinations = (
        db.query(
            SecurityEvent.destination_ip,
            func.count(SecurityEvent.id).label("event_count")
        )
        .filter(SecurityEvent.destination_ip.isnot(None))
        .group_by(SecurityEvent.destination_ip)
        .order_by(func.count(SecurityEvent.id).desc())
        .limit(5)
        .all()
    )

    suspicious_events = db.query(SecurityEvent).filter(
        SecurityEvent.severity.in_(["high", "critical"])
    ).count()

    return {
        "total_connections": total_connections,
        "protocol_distribution": [
            {
                "protocol": protocol or "Unknown",
                "count": count
            }
            for protocol, count in protocols
        ],
        "top_source_ips": [
            {
                "ip": ip,
                "event_count": count
            }
            for ip, count in top_sources
        ],
        "top_destination_ips": [
            {
                "ip": ip,
                "event_count": count
            }
            for ip, count in top_destinations
        ],
        "high_severity_events": suspicious_events,
        "analysis_type": "Event-log-based network summary"
    }


@router.get("/connections")
def get_network_connections(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 100))

    events = (
        db.query(SecurityEvent)
        .filter(SecurityEvent.source_ip.isnot(None))
        .order_by(SecurityEvent.created_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "event_id": event.id,
            "source_ip": event.source_ip,
            "destination_ip": event.destination_ip,
            "source_port": event.source_port,
            "destination_port": event.destination_port,
            "protocol": event.protocol,
            "bytes_transferred": event.bytes_transferred,
            "severity": event.severity,
            "created_at": event.created_at
        }
        for event in events
    ]
