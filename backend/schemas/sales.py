"""Sales data models — Leads, Deals, and Follow-ups for the Sales Agent.

Design rule: Models are pure data + computed properties.
Agents consume them via the SalesStore — never touch data directly.
"""

from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class Lead(BaseModel):
    """A prospective client or company in the sales funnel."""

    id: str = Field(default_factory=lambda: f"lead-{uuid.uuid4().hex[:6]}")
    company_name: str
    contact_name: str
    contact_role: str = "Decision Maker"
    industry: str = "Technology"
    status: str  # "new" | "contacted" | "qualified" | "unqualified"
    score: int = Field(default=50, ge=0, le=100)  # Lead score 0-100
    source: str = "organic"  # "organic" | "referral" | "outbound" | "event" | "website"
    created_at: datetime = Field(default_factory=datetime.now)
    last_contacted: Optional[datetime] = None
    notes: str = ""

    @property
    def priority_tier(self) -> str:
        """Hot / Warm / Cold based on score."""
        if self.score >= 85:
            return "hot"
        elif self.score >= 50:
            return "warm"
        return "cold"

    @property
    def days_since_contact(self) -> int:
        """Days since last outreach (or since creation if never contacted)."""
        ref = self.last_contacted or self.created_at
        return (datetime.now() - ref).days

    @property
    def is_neglected(self) -> bool:
        """True if active lead hasn't been contacted in >7 days."""
        if self.status in ("unqualified",):
            return False
        return self.days_since_contact > 7

    def to_dict(self) -> dict:
        return {
            **self.model_dump(),
            "priority_tier": self.priority_tier,
            "days_since_contact": self.days_since_contact,
            "is_neglected": self.is_neglected,
        }


class Deal(BaseModel):
    """A qualified opportunity moving through the sales pipeline."""

    id: str = Field(default_factory=lambda: f"deal-{uuid.uuid4().hex[:6]}")
    lead_id: str
    title: str
    owner: str  # Sales rep responsible
    value: float  # Expected revenue in ₹
    stage: str  # "discovery" | "proposal" | "negotiation" | "closed_won" | "closed_lost"
    probability: int = Field(default=10, ge=0, le=100)
    created_at: datetime = Field(default_factory=datetime.now)
    expected_close_date: datetime
    last_activity: Optional[datetime] = None
    technical_blocker: bool = False
    blocker_description: str = ""
    notes: str = ""

    @property
    def is_stagnant(self) -> bool:
        """Deal stuck in the same stage >14 days with no activity."""
        if self.stage in ("closed_won", "closed_lost"):
            return False
        if not self.last_activity:
            return (datetime.now() - self.created_at).days > 14
        return (datetime.now() - self.last_activity).days > 14

    @property
    def is_at_risk(self) -> bool:
        """Closing soon with no recent activity, or has a technical blocker."""
        if self.stage in ("closed_won", "closed_lost"):
            return False
        if self.technical_blocker:
            return True
        days_to_close = (self.expected_close_date - datetime.now()).days
        if days_to_close < 7:
            if not self.last_activity or (datetime.now() - self.last_activity).days > 3:
                return True
        return False

    @property
    def days_in_stage(self) -> int:
        """Days since last activity (proxy for time in current stage)."""
        if not self.last_activity:
            return (datetime.now() - self.created_at).days
        return (datetime.now() - self.last_activity).days

    @property
    def weighted_value(self) -> float:
        """Expected value weighted by close probability."""
        return round(self.value * (self.probability / 100), 2)

    @property
    def is_high_value(self) -> bool:
        """True if deal value >= ₹2,00,000."""
        return self.value >= 200000

    def to_dict(self) -> dict:
        return {
            **self.model_dump(),
            "is_stagnant": self.is_stagnant,
            "is_at_risk": self.is_at_risk,
            "days_in_stage": self.days_in_stage,
            "weighted_value": self.weighted_value,
            "is_high_value": self.is_high_value,
        }


class FollowUp(BaseModel):
    """A scheduled outreach task for a sales rep."""

    id: str = Field(default_factory=lambda: f"fu-{uuid.uuid4().hex[:6]}")
    target_id: str  # Lead or Deal ID
    target_type: str  # "lead" | "deal"
    target_name: str = ""  # Company or deal title for display
    owner: str  # Sales rep
    action: str  # "email" | "call" | "demo" | "proposal" | "whatsapp"
    due_date: datetime
    status: str = "pending"  # "pending" | "completed" | "cancelled"
    suggested_message: str = ""  # AI-generated suggestion
    notes: str = ""

    @property
    def is_overdue(self) -> bool:
        """True if pending and past due date."""
        if self.status != "pending":
            return False
        return datetime.now() > self.due_date

    @property
    def days_overdue(self) -> int:
        """Number of days past due (0 if not overdue)."""
        if not self.is_overdue:
            return 0
        return (datetime.now() - self.due_date).days

    def to_dict(self) -> dict:
        return {
            **self.model_dump(),
            "is_overdue": self.is_overdue,
            "days_overdue": self.days_overdue,
        }
