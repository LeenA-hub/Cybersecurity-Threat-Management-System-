
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.database import models
from app.database.connection import Base


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)

    source_ip = Column(String(45), nullable=True)
    destination_ip = Column(String(45), nullable=True)


    event_type = Column(String(100), nullable=False)
    protocol = Column(String(20), nullable=True)

    source_port = Column(Integer, nullable=True)
    destination_port = Column(Integer, nullable=True)

    bytes_transferred = Column(Integer, default=0)
    duration = Column(Float, default=0.0)

    severity = Column(String(20), default="low")
    description = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class SecurityIncident(Base):
    __tablename__ = "security_incidents"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)

    severity = Column(String(20), default="medium")
    status = Column(String(30), default="open")

    event_id = Column(
        Integer,
        ForeignKey("security_events.id"),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

