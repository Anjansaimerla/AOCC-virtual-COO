"""Task data model — represents work items tracked by the Ops Agent."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
import uuid


class Task(BaseModel):
    """A work item/task being monitored by the Ops Agent."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str
    status: str  # "todo" | "in_progress" | "review" | "done" | "blocked"
    assignee: str  # Person responsible
    team: str  # Team name
    priority: str = "medium"  # "critical" | "high" | "medium" | "low"
    days_allotted: int = 5  # Days allocated for the task
    started_at: Optional[datetime] = None  # When moved to "in_progress"
    due_date: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    dependencies: list[str] = Field(default_factory=list)  # IDs of blocking tasks
    pipeline_stage: str = "backlog"  # backlog | development | qa | staging | production
    tags: list[str] = Field(default_factory=list)
    last_activity: Optional[datetime] = None  # Last update timestamp

    @property
    def is_overdue(self) -> bool:
        """Check if task is past its due date."""
        if self.status in ("done",):
            return False
        return datetime.now() > self.due_date

    @property
    def is_overdue_in_progress(self) -> bool:
        """Check if task is still 'in_progress' past its allotted time."""
        if self.status != "in_progress" or not self.started_at:
            return False
        elapsed_days = (datetime.now() - self.started_at).days
        return elapsed_days > self.days_allotted

    @property
    def days_overdue(self) -> int:
        """Number of days past the allotted time (for in-progress tasks)."""
        if not self.started_at:
            return 0
        elapsed = (datetime.now() - self.started_at).days
        return max(0, elapsed - self.days_allotted)

    @property
    def elapsed_days(self) -> int:
        """Number of days since the task was started."""
        if not self.started_at:
            return 0
        return (datetime.now() - self.started_at).days

    @property
    def is_inactive(self) -> bool:
        """Check if task has had no activity for a long time."""
        if self.status in ("done",):
            return False
        if not self.last_activity:
            return True
        hours_since = (datetime.now() - self.last_activity).total_seconds() / 3600
        return hours_since > 48

    @property
    def is_blocked(self) -> bool:
        return self.status == "blocked"


class TeamMember(BaseModel):
    """A team member being monitored for capacity."""

    name: str
    role: str
    team: str
    capacity: float = 1.0  # 1.0 = 100%, 1.2 = 120% (overallocated)
    assigned_tasks: int = 0
    max_tasks: int = 5


class SprintData(BaseModel):
    """Sprint-level metrics."""

    sprint_id: str
    name: str
    start_date: datetime
    end_date: datetime
    total_points: int
    completed_points: int
    team: str

    @property
    def velocity_pct(self) -> float:
        if self.total_points == 0:
            return 0.0
        return round((self.completed_points / self.total_points) * 100, 1)

    @property
    def is_at_risk(self) -> bool:
        """Sprint is at risk if velocity is below 60% past midpoint."""
        now = datetime.now()
        total_duration = (self.end_date - self.start_date).days
        elapsed = (now - self.start_date).days
        if total_duration == 0:
            return False
        progress_pct = elapsed / total_duration
        return progress_pct > 0.5 and self.velocity_pct < 60
