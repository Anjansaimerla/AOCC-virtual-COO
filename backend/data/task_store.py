"""Task Store — In-memory data store for tasks, team members, and sprints."""

from ..schemas.task import Task, TeamMember, SprintData
from .mock_data import generate_tasks, generate_team_members, generate_sprint_data
from ..core.logger import ops_logger


class TaskStore:
    """Central data store. Simulated for now, can be swapped with real DB/integrations."""

    def __init__(self):
        self.tasks: list[Task] = []
        self.team_members: list[TeamMember] = []
        self.sprints: list[SprintData] = []
        self._initialized = False

    def initialize(self):
        """Load initial data (mock or real)."""
        if self._initialized:
            return

        ops_logger.info("Initializing task store with mock data...")
        self.tasks = generate_tasks(30)
        self.team_members = generate_team_members()
        self.sprints = generate_sprint_data()
        self._initialized = True

        ops_logger.info(
            f"Loaded {len(self.tasks)} tasks, "
            f"{len(self.team_members)} team members, "
            f"{len(self.sprints)} sprints"
        )

    def get_tasks_by_status(self, status: str) -> list[Task]:
        return [t for t in self.tasks if t.status == status]

    def get_tasks_by_team(self, team: str) -> list[Task]:
        return [t for t in self.tasks if t.team == team]

    def get_tasks_by_assignee(self, assignee: str) -> list[Task]:
        return [t for t in self.tasks if t.assignee == assignee]

    def get_overdue_in_progress(self) -> list[Task]:
        """Get tasks that are still 'in_progress' past their allotted time."""
        return [t for t in self.tasks if t.is_overdue_in_progress]

    def get_overdue_tasks(self) -> list[Task]:
        """Get all overdue tasks (any status)."""
        return [t for t in self.tasks if t.is_overdue]

    def get_blocked_tasks(self) -> list[Task]:
        return [t for t in self.tasks if t.is_blocked]

    def get_inactive_tasks(self) -> list[Task]:
        """Tasks with no activity for 48+ hours."""
        return [t for t in self.tasks if t.is_inactive and t.status not in ("todo", "done")]

    def get_overallocated_members(self) -> list[TeamMember]:
        """Team members at >100% capacity."""
        return [m for m in self.team_members if m.capacity > 1.0]

    def get_current_sprint(self) -> SprintData | None:
        if not self.sprints:
            return None
        return self.sprints[-1]  # Last sprint is current

    def get_completion_rate(self) -> float:
        """Overall task completion rate."""
        if not self.tasks:
            return 0.0
        done = len([t for t in self.tasks if t.status == "done"])
        return round((done / len(self.tasks)) * 100, 1)

    def get_pipeline_distribution(self) -> dict[str, int]:
        """Count of tasks in each pipeline stage."""
        dist = {}
        for t in self.tasks:
            dist[t.pipeline_stage] = dist.get(t.pipeline_stage, 0) + 1
        return dist

    def get_summary_stats(self) -> dict:
        """Quick summary stats for the dashboard."""
        return {
            "total_tasks": len(self.tasks),
            "in_progress": len(self.get_tasks_by_status("in_progress")),
            "blocked": len(self.get_blocked_tasks()),
            "overdue": len(self.get_overdue_tasks()),
            "overdue_in_progress": len(self.get_overdue_in_progress()),
            "inactive": len(self.get_inactive_tasks()),
            "completion_rate": self.get_completion_rate(),
            "overallocated_members": len(self.get_overallocated_members()),
        }


# Singleton
task_store = TaskStore()
