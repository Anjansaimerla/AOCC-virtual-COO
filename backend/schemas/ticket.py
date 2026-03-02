"""Ticket data model — represents support tickets tracked by the Support Agent."""

from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field
import uuid


class Ticket(BaseModel):
    """A support ticket being monitored by the Support Agent."""

    id: str = Field(default_factory=lambda: f"tick-{uuid.uuid4().hex[:8]}")
    customer_id: str
    ticket_status: Literal["open", "pending", "resolved", "closed"] = "open"
    issue_type: str  # "technical", "billing", "refund", "feature_request", etc.
    severity: Literal["low", "medium", "high", "critical"] = "medium"
    customer_tier: Literal["normal", "premium", "VIP"] = "normal"
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)
    sla_deadline: datetime
    assigned_owner: Optional[str] = None

    @property
    def is_sla_breached(self) -> bool:
        """Check if the SLA deadline has passed for an unresolved ticket."""
        if self.ticket_status in ("resolved", "closed"):
            return False
        return datetime.now() > self.sla_deadline

    @property
    def is_sla_at_risk(self) -> bool:
        """Check if the SLA deadline is approaching (within 4 hours)."""
        if self.ticket_status in ("resolved", "closed") or self.is_sla_breached:
            return False
        time_to_deadline = (self.sla_deadline - datetime.now()).total_seconds() / 3600
        return 0 < time_to_deadline <= 4

    @property
    def is_stagnant(self) -> bool:
        """Check if the ticket has had no updates for more than 24 hours."""
        if self.ticket_status in ("resolved", "closed"):
            return False
        hours_since_update = (datetime.now() - self.last_updated).total_seconds() / 3600
        return hours_since_update > 24

    @property
    def hours_since_creation(self) -> float:
        """Number of hours since the ticket was created."""
        return (datetime.now() - self.created_at).total_seconds() / 3600

    @property
    def hours_until_sla(self) -> float:
        """Number of hours remaining until SLA deadline."""
        return (self.sla_deadline - datetime.now()).total_seconds() / 3600
