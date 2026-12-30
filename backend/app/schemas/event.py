
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class SecurityEventCreate(BaseModel):
    source_ip: str | None = None
    destination_ip: str | None = None

    event_type: str = Field(min_length=2)
    protocol: str | None = None

    source_port: int | None = Field(default=None, ge=0, le=65535)
    destination_port: int | None = Field(default=None, ge=0, le=65535)

    bytes_transferred: int = Field(default=0, ge=0)
    duration: float = Field(default=0.0, ge=0)

    severity: str = "low"
    description: str | None = None


class SecurityEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_ip: str | None
    destination_ip: str | None
    event_type: str
    protocol: str | None
    source_port: int | None
    destination_port: int | None
    bytes_transferred: int
    duration: float
    severity: str
    description: str | None
    created_at: datetime
