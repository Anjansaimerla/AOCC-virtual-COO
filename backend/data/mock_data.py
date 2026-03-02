"""Mock data generator — creates deterministic, high-impact scenarios for presentations."""

from datetime import datetime, timedelta
from ..schemas.task import Task, TeamMember, SprintData

# ─── Hardcoded Scenario Data ──────────────────────────────────────

# We use a deterministic "now" relative to the presentation so the data
# always looks exactly the same (e.g., 5 days overdue) whenever the server boots.
now = datetime.now()

def generate_tasks(count: int = 30) -> list[Task]:
    """Generate a specific, hardcoded set of tasks designed to trigger Agent alerts."""
    
    tasks = [
        # --- OVERDUE IN PROGRESS (Critical Alerts) ---
        Task(
            id="task-101",
            title="Implement SSO Authentication for Enterprise Clients",
            status="in_progress",
            assignee="Rohan Gupta",
            team="backend",
            priority="critical",
            days_allotted=5,
            started_at=now - timedelta(days=12), # 7 days overdue
            due_date=now - timedelta(days=7),
            pipeline_stage="development",
            last_activity=now - timedelta(hours=2)
        ),
        Task(
            id="task-102",
            title="Fix Payment Gateway Timeout Issue (Stripe)",
            status="in_progress",
            assignee="Sneha Rao",
            team="frontend",
            priority="high",
            days_allotted=3,
            started_at=now - timedelta(days=6), # 3 days overdue
            due_date=now - timedelta(days=3),
            pipeline_stage="development",
            last_activity=now - timedelta(hours=5)
        ),
        
        # --- BLOCKED TASKS (Bottleneck Alerts) ---
        Task(
            id="task-201",
            title="Provision new AWS RDS instances for Q3 load",
            status="blocked",
            assignee="Siddharth Kumar",
            team="devops",
            priority="high",
            days_allotted=2,
            started_at=now - timedelta(days=4),
            due_date=now + timedelta(days=1),
            pipeline_stage="development",
            dependencies=["task-202"], # Blocked by security review
            last_activity=now - timedelta(hours=24)
        ),
        Task(
            id="task-203",
            title="Migrate legacy user data to PostgreSQL",
            status="blocked",
            assignee="Meera Joshi",
            team="devops",
            priority="medium",
            days_allotted=5,
            started_at=now - timedelta(days=6),
            due_date=now + timedelta(days=2),
            pipeline_stage="development",
            dependencies=["task-202"], 
            last_activity=now - timedelta(hours=48)
        ),
        Task(
            id="task-204",
            title="Update GraphQL schema for mobile team",
            status="blocked",
            assignee="Priya Nair",
            team="backend",
            priority="high",
            days_allotted=4,
            started_at=now - timedelta(days=3),
            due_date=now + timedelta(days=2),
            pipeline_stage="development",
            dependencies=["task-101"], # Blocked by the overdue SSO auth
            last_activity=now - timedelta(hours=12)
        ),

        # --- INACTIVE TASKS (Low Activity Alerts) ---
        Task(
            id="task-301",
            title="Write documentation for new reporting API",
            status="todo",
            assignee="Aarav Sharma",
            team="backend",
            priority="low",
            days_allotted=2,
            due_date=now + timedelta(days=14),
            pipeline_stage="backlog",
            last_activity=now - timedelta(days=5) # Inactive for 5 days
        ),
        
        # --- STANDARD / HEALTHY TASKS (Padding) ---
        Task(
            id="task-401",
            title="Design updated landing page hero section",
            status="done",
            assignee="Ananya Iyer",
            team="frontend",
            priority="medium",
            days_allotted=4,
            started_at=now - timedelta(days=10),
            completed_at=now - timedelta(days=6),
            due_date=now - timedelta(days=5),
            pipeline_stage="production",
            last_activity=now - timedelta(days=6)
        ),
        Task(
            id="task-402",
            title="Conduct Q3 security audit",
            status="in_progress",
            assignee="Arjun Das",
            team="qa",
            priority="high",
            days_allotted=10,
            started_at=now - timedelta(days=2),
            due_date=now + timedelta(days=8),
            pipeline_stage="qa",
            last_activity=now - timedelta(hours=1)
        ),
    ]
    
    # QA Bottleneck (Many QA tasks queued)
    for i in range(7):
        tasks.append(
            Task(
                id=f"qa-queue-{i}",
                title=f"E2E Testing Module {i+1}",
                status="review",
                assignee="Kavya Reddy",
                team="qa",
                priority="medium",
                days_allotted=2,
                started_at=now - timedelta(days=1),
                due_date=now + timedelta(days=3),
                pipeline_stage="qa",
                last_activity=now - timedelta(hours=i)
            )
        )

    return tasks

def generate_team_members() -> list[TeamMember]:
    """Generate team members with specific overallocation scenarios."""
    return [
        # Overallocated member (Critical Alert)
        TeamMember(
            name="Rohan Gupta",
            role="Lead Backend",
            team="backend",
            capacity=1.35, # 135% capacity
            assigned_tasks=7,
            max_tasks=5
        ),
        # Slightly overallocated
        TeamMember(
            name="Kavya Reddy",
            role="QA Analyst",
            team="qa",
            capacity=1.15, # 115% capacity
            assigned_tasks=6,
            max_tasks=5
        ),
        # Normal capacity
        TeamMember(name="Sneha Rao", role="Frontend Eng", team="frontend", capacity=0.90, assigned_tasks=4, max_tasks=5),
        TeamMember(name="Siddharth Kumar", role="DevOps Eng", team="devops", capacity=0.85, assigned_tasks=4, max_tasks=5),
        TeamMember(name="Priya Nair", role="Backend Eng", team="backend", capacity=0.60, assigned_tasks=3, max_tasks=5),
        TeamMember(name="Meera Joshi", role="DevOps Lead", team="devops", capacity=0.95, assigned_tasks=5, max_tasks=5),
        TeamMember(name="Arjun Das", role="QA Lead", team="qa", capacity=0.75, assigned_tasks=3, max_tasks=5),
        TeamMember(name="Ananya Iyer", role="UI Designer", team="frontend", capacity=0.40, assigned_tasks=2, max_tasks=5),
        TeamMember(name="Aarav Sharma", role="Backend Eng", team="backend", capacity=0.50, assigned_tasks=2, max_tasks=5),
    ]

def generate_sprint_data() -> list[SprintData]:
    """Generate sprint data showing a current sprint at risk."""
    now = datetime.now()
    
    return [
        SprintData(
            sprint_id="sprint-1",
            name="Sprint 1 — Completed",
            start_date=now - timedelta(weeks=4),
            end_date=now - timedelta(weeks=2),
            total_points=65,
            completed_points=60, # 92% velocity
            team="frontend"
        ),
        SprintData(
            sprint_id="sprint-2",
            name="Sprint 2 — Current (At Risk)",
            start_date=now - timedelta(days=10), # 10 days into a 14 day sprint
            end_date=now + timedelta(days=4),
            total_points=80,
            completed_points=35, # Only 43% complete past midpoint (triggers alert)
            team="backend"
        )
    ]
