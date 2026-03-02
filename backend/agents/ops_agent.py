"""
Ops Agent — Operations Monitor

The core AI agent responsible for:
1. Task monitoring (completion rates, blocked items, overdue deadlines)
2. Overdue "in progress" alert with person-in-charge notification
3. Bottleneck detection (pipeline blocks, resource overallocation)
4. Velocity tracking (sprint burndown, capacity analysis)
5. AI reasoning via Gemini (pattern analysis, intelligent insights)
6. Rule-based checks (hard thresholds)
7. Escalation to humans
8. Cross-agent communication via A2A protocol
"""

import asyncio
from datetime import datetime
from typing import Optional

from google import genai

from ..core.config import settings
from ..core.logger import ops_logger
from ..data.task_store import task_store
from ..schemas.finding import Finding
from ..schemas.alert import Alert, Escalation
from ..a2a.router import send_alert, send_info


class OpsAgent:
    """Autonomous operations monitoring agent."""

    AGENT_ID = "ops"
    NAME = "Ops Agent"
    ROLE = "Operations Monitor"

    def __init__(self):
        self.status: str = "idle"  # idle | monitoring | investigating | escalating
        self.current_action: str = "Initializing..."
        self.findings: list[Finding] = []
        self.alerts: list[Alert] = []
        self.escalations: list[Escalation] = []
        self.scan_count: int = 0
        self.last_scan: Optional[datetime] = None
        self._gemini_client = None
        self._running = False

    # ─── Initialization ────────────────────────────────────────────

    async def initialize(self):
        """Set up the agent: load data, initialize Gemini."""
        ops_logger.info("Initializing Ops Agent...")
        self.status = "monitoring"
        self.current_action = "Loading data store..."

        # Initialize data
        task_store.initialize()

        # Initialize Gemini if key is available
        if settings.has_gemini_key:
            try:
                self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
                ops_logger.info("✅ Gemini AI connected successfully")
            except Exception as e:
                ops_logger.warning(f"⚠️  Gemini init failed: {e}. Running rule-based only.")
                self._gemini_client = None
        else:
            ops_logger.info("ℹ️  No Gemini API key. Running in rule-based mode only.")

        self.current_action = "Ready — monitoring operations"
        ops_logger.info("✅ Ops Agent initialized and ready")

    # ─── Main Scan Loop ────────────────────────────────────────────

    async def start_monitoring(self):
        """Start the continuous monitoring loop."""
        self._running = True
        ops_logger.info(f"Starting monitoring loop (interval: {settings.OPS_SCAN_INTERVAL}s)")

        while self._running:
            await self.run_scan()
            await asyncio.sleep(settings.OPS_SCAN_INTERVAL)

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self._running = False
        self.status = "idle"
        self.current_action = "Monitoring paused"
        ops_logger.info("Monitoring stopped")

    # ─── Full Scan ─────────────────────────────────────────────────

    async def run_scan(self) -> dict:
        """Run a complete operations scan — the core agent action."""
        self.status = "monitoring"
        self.scan_count += 1
        self.last_scan = datetime.now()
        scan_findings: list[Finding] = []
        scan_alerts: list[Alert] = []

        ops_logger.info(f"═══ SCAN #{self.scan_count} STARTED ═══")

        # 1. Check overdue in-progress tasks (KEY FEATURE)
        self.current_action = "Checking overdue in-progress tasks..."
        overdue_findings, overdue_alerts = self._check_overdue_in_progress()
        scan_findings.extend(overdue_findings)
        scan_alerts.extend(overdue_alerts)

        # 2. Check blocked tasks
        self.current_action = "Scanning for blocked tasks..."
        blocked_findings = self._check_blocked_tasks()
        scan_findings.extend(blocked_findings)

        # 3. Check bottlenecks
        self.current_action = "Detecting pipeline bottlenecks..."
        bottleneck_findings = self._check_bottlenecks()
        scan_findings.extend(bottleneck_findings)

        # 4. Check team capacity
        self.current_action = "Analyzing team capacity..."
        capacity_findings, capacity_alerts = self._check_capacity()
        scan_findings.extend(capacity_findings)
        scan_alerts.extend(capacity_alerts)

        # 5. Check sprint velocity
        self.current_action = "Tracking sprint velocity..."
        velocity_findings = self._check_velocity()
        scan_findings.extend(velocity_findings)

        # 6. Check inactive tasks
        self.current_action = "Checking for inactive tasks..."
        inactive_findings = self._check_inactive_tasks()
        scan_findings.extend(inactive_findings)

        # 7. AI reasoning (if Gemini is available)
        if self._gemini_client:
            self.status = "investigating"
            self.current_action = "Running AI analysis with Gemini..."
            ai_findings = await self._run_ai_analysis()
            scan_findings.extend(ai_findings)

        # 8. Escalate critical findings
        self.current_action = "Processing escalations..."
        new_escalations = self._process_escalations(scan_findings, scan_alerts)

        # 9. Cross-agent communication
        self.current_action = "Communicating with other agents..."
        self._send_cross_agent_updates(scan_findings)

        # Store results
        self.findings.extend(scan_findings)
        self.alerts.extend(scan_alerts)
        self.escalations.extend(new_escalations)

        # Trim old data (keep last 200)
        self.findings = self.findings[-200:]
        self.alerts = self.alerts[-100:]

        self.status = "monitoring"
        self.current_action = "Monitoring — awaiting next scan"

        ops_logger.info(
            f"═══ SCAN #{self.scan_count} COMPLETE ═══ "
            f"findings={len(scan_findings)} alerts={len(scan_alerts)} escalations={len(new_escalations)}"
        )

        return {
            "scan_number": self.scan_count,
            "findings": len(scan_findings),
            "alerts": len(scan_alerts),
            "escalations": len(new_escalations),
            "timestamp": self.last_scan.isoformat(),
        }

    # ─── Rule-Based Checks ─────────────────────────────────────────

    def _check_overdue_in_progress(self) -> tuple[list[Finding], list[Alert]]:
        """
        KEY FEATURE: Check for tasks still 'in_progress' past allotted time.
        Alert the person in charge.
        """
        findings = []
        alerts = []
        overdue_tasks = task_store.get_overdue_in_progress()

        for task in overdue_tasks:
            finding = Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Task overdue while still in progress: {task.title}",
                description=(
                    f"Task \"{task.title}\" has been in progress for {task.elapsed_days} days "
                    f"but was allotted only {task.days_allotted} days. "
                    f"It is now {task.days_overdue} day(s) overdue. "
                    f"Assigned to: {task.assignee} ({task.team} team)"
                ),
                severity="critical" if task.days_overdue > 3 else "high",
                category="task_overdue",
                related_tasks=[task.id],
                data={
                    "task_id": task.id,
                    "assignee": task.assignee,
                    "team": task.team,
                    "days_allotted": task.days_allotted,
                    "elapsed_days": task.elapsed_days,
                    "days_overdue": task.days_overdue,
                },
            )
            findings.append(finding)

            alert = Alert(
                agent_id=self.AGENT_ID,
                title=f"⚠️ OVERDUE: {task.title}",
                description=(
                    f"This task has been in progress for {task.elapsed_days} days "
                    f"(allotted: {task.days_allotted} days, overdue by: {task.days_overdue} days). "
                    f"Person in charge: {task.assignee}"
                ),
                severity="critical" if task.days_overdue > 3 else "high",
                category="overdue_task",
                assignee=task.assignee,
                task_id=task.id,
                metadata={
                    "team": task.team,
                    "priority": task.priority,
                    "days_overdue": task.days_overdue,
                },
            )
            alerts.append(alert)

            ops_logger.warning(
                f"🚨 OVERDUE IN-PROGRESS: \"{task.title}\" | "
                f"Assignee: {task.assignee} | "
                f"Elapsed: {task.elapsed_days}d / Allotted: {task.days_allotted}d | "
                f"Overdue by: {task.days_overdue}d"
            )

        if overdue_tasks:
            ops_logger.info(f"Found {len(overdue_tasks)} overdue in-progress tasks")

        return findings, alerts

    def _check_blocked_tasks(self) -> list[Finding]:
        """Check for blocked tasks."""
        findings = []
        blocked = task_store.get_blocked_tasks()

        if len(blocked) >= settings.BLOCKED_TASKS_THRESHOLD:
            finding = Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"{len(blocked)} tasks are currently blocked",
                description=(
                    f"{len(blocked)} tasks are blocked, exceeding threshold of "
                    f"{settings.BLOCKED_TASKS_THRESHOLD}. "
                    f"Blocked tasks: {', '.join(t.title[:40] for t in blocked[:5])}"
                ),
                severity="high",
                category="bottleneck",
                related_tasks=[t.id for t in blocked],
            )
            findings.append(finding)

        for task in blocked:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Blocked: {task.title}",
                description=f"Task \"{task.title}\" is blocked. Assignee: {task.assignee}, Team: {task.team}",
                severity="medium",
                category="bottleneck",
                related_tasks=[task.id],
                data={"assignee": task.assignee, "team": task.team, "dependencies": task.dependencies},
            ))

        return findings

    def _check_bottlenecks(self) -> list[Finding]:
        """Detect pipeline bottlenecks — stages with too many queued items."""
        findings = []
        pipeline = task_store.get_pipeline_distribution()

        for stage, count in pipeline.items():
            if count > 8 and stage not in ("production", "backlog"):
                findings.append(Finding(
                    agent_id=self.AGENT_ID,
                    type="rule_based",
                    title=f"Pipeline bottleneck in '{stage}' stage",
                    description=f"{count} tasks queued in the '{stage}' stage — possible bottleneck",
                    severity="high",
                    category="bottleneck",
                    data={"stage": stage, "count": count},
                ))

        return findings

    def _check_capacity(self) -> tuple[list[Finding], list[Alert]]:
        """Check team member capacity for overallocation."""
        findings = []
        alerts = []
        overallocated = task_store.get_overallocated_members()

        for member in overallocated:
            severity = "critical" if member.capacity > 1.3 else "high"
            finding = Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Resource overallocation: {member.name}",
                description=(
                    f"{member.name} ({member.team} team) is at {int(member.capacity * 100)}% capacity "
                    f"({member.assigned_tasks} tasks assigned, max {member.max_tasks})"
                ),
                severity=severity,
                category="capacity",
                data={
                    "name": member.name,
                    "team": member.team,
                    "capacity_pct": int(member.capacity * 100),
                    "assigned": member.assigned_tasks,
                    "max": member.max_tasks,
                },
            )
            findings.append(finding)

            if member.capacity > settings.CAPACITY_ALERT_THRESHOLD:
                alert = Alert(
                    agent_id=self.AGENT_ID,
                    title=f"Overallocated: {member.name} at {int(member.capacity * 100)}%",
                    description=(
                        f"{member.name} from {member.team} team is overallocated at "
                        f"{int(member.capacity * 100)}% with {member.assigned_tasks} tasks"
                    ),
                    severity=severity,
                    category="capacity",
                    assignee=member.name,
                )
                alerts.append(alert)

        return findings, alerts

    def _check_velocity(self) -> list[Finding]:
        """Track sprint velocity and burndown."""
        findings = []
        sprint = task_store.get_current_sprint()

        if sprint:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Sprint velocity: {sprint.velocity_pct}%",
                description=(
                    f"Current sprint \"{sprint.name}\" is at {sprint.velocity_pct}% completion "
                    f"({sprint.completed_points}/{sprint.total_points} points)"
                ),
                severity="low" if sprint.velocity_pct > 70 else ("high" if sprint.is_at_risk else "medium"),
                category="velocity",
                data={
                    "sprint_id": sprint.sprint_id,
                    "velocity_pct": sprint.velocity_pct,
                    "completed": sprint.completed_points,
                    "total": sprint.total_points,
                    "at_risk": sprint.is_at_risk,
                },
            ))

            if sprint.is_at_risk:
                findings.append(Finding(
                    agent_id=self.AGENT_ID,
                    type="rule_based",
                    title=f"⚠️ Sprint at risk: {sprint.name}",
                    description=f"Sprint is past midpoint but only {sprint.velocity_pct}% complete",
                    severity="high",
                    category="velocity",
                ))

        return findings

    def _check_inactive_tasks(self) -> list[Finding]:
        """Check for tasks with no activity for 48+ hours."""
        findings = []
        inactive = task_store.get_inactive_tasks()

        for task in inactive[:5]:  # Limit to top 5
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Inactive task: {task.title}",
                description=(
                    f"No activity on \"{task.title}\" for 48+ hours. "
                    f"Status: {task.status}, Assignee: {task.assignee}"
                ),
                severity="medium",
                category="inactivity",
                related_tasks=[task.id],
                data={"assignee": task.assignee, "status": task.status, "team": task.team},
            ))

        return findings

    # ─── AI Reasoning ──────────────────────────────────────────────

    async def _run_ai_analysis(self) -> list[Finding]:
        """Use Gemini to analyze operational data and generate insights."""
        if not self._gemini_client:
            return []

        findings = []
        stats = task_store.get_summary_stats()

        prompt = f"""You are an AI Operations Agent (Ops Agent) analyzing a company's task management data.
Analyze the following operations data and provide 2-3 KEY insights. Be specific, actionable, and concise.

CURRENT OPERATIONS DATA:
- Total tasks: {stats['total_tasks']}
- In progress: {stats['in_progress']}
- Blocked: {stats['blocked']}
- Overdue: {stats['overdue']}
- Overdue while still in-progress: {stats['overdue_in_progress']}
- Inactive (48+ hrs): {stats['inactive']}
- Completion rate: {stats['completion_rate']}%
- Overallocated team members: {stats['overallocated_members']}

PIPELINE DISTRIBUTION:
{task_store.get_pipeline_distribution()}

OVERDUE IN-PROGRESS TASKS:
{chr(10).join(f'- "{t.title}" assigned to {t.assignee} ({t.team}), {t.days_overdue}d overdue' for t in task_store.get_overdue_in_progress()[:5]) or 'None'}

BLOCKED TASKS:
{chr(10).join(f'- "{t.title}" assigned to {t.assignee} ({t.team})' for t in task_store.get_blocked_tasks()[:5]) or 'None'}

For each insight provide:
1. A short title (max 10 words)
2. A detailed description (2-3 sentences)
3. Severity: critical, high, medium, or low
4. Category: pattern, bottleneck, velocity, capacity, or task_overdue

Format each insight as:
TITLE: <title>
DESCRIPTION: <description>
SEVERITY: <severity>
CATEGORY: <category>
---"""

        try:
            ops_logger.info("🧠 Querying Gemini for AI analysis...")
            response = self._gemini_client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )

            # Parse response
            text = response.text
            insights = text.split("---")

            for insight_text in insights:
                insight_text = insight_text.strip()
                if not insight_text or "TITLE:" not in insight_text:
                    continue

                # Parse fields
                lines = {}
                for line in insight_text.split("\n"):
                    line = line.strip()
                    if line.startswith("TITLE:"):
                        lines["title"] = line.replace("TITLE:", "").strip()
                    elif line.startswith("DESCRIPTION:"):
                        lines["description"] = line.replace("DESCRIPTION:", "").strip()
                    elif line.startswith("SEVERITY:"):
                        lines["severity"] = line.replace("SEVERITY:", "").strip().lower()
                    elif line.startswith("CATEGORY:"):
                        lines["category"] = line.replace("CATEGORY:", "").strip().lower()

                if "title" in lines and "description" in lines:
                    severity = lines.get("severity", "medium")
                    if severity not in ("critical", "high", "medium", "low"):
                        severity = "medium"

                    finding = Finding(
                        agent_id=self.AGENT_ID,
                        type="ai_insight",
                        title=f"🧠 {lines['title']}",
                        description=lines["description"],
                        severity=severity,
                        category=lines.get("category", "pattern"),
                        ai_generated=True,
                        data={"raw_response": insight_text},
                    )
                    findings.append(finding)
                    ops_logger.info(f"🧠 AI Insight: {lines['title']}")

        except Exception as e:
            ops_logger.error(f"Gemini AI analysis failed: {e}")

        return findings

    # ─── Escalation ────────────────────────────────────────────────

    def _process_escalations(self, findings: list[Finding], alerts: list[Alert]) -> list[Escalation]:
        """Create escalations for critical items that need human attention."""
        escalations = []

        # Escalate critical alerts
        for alert in alerts:
            if alert.severity in ("critical", "high"):
                esc = Escalation(
                    agent_id=self.AGENT_ID,
                    title=alert.title,
                    context=alert.description,
                    severity=alert.severity,
                    suggested_action=f"Review and take action on this {alert.category} issue",
                    assignee=alert.assignee,
                    task_id=alert.task_id,
                )
                escalations.append(esc)
                ops_logger.warning(f"⬆️ ESCALATED: {alert.title}")

        # Escalate critical AI findings
        for finding in findings:
            if finding.severity == "critical" and finding.ai_generated:
                esc = Escalation(
                    agent_id=self.AGENT_ID,
                    title=finding.title,
                    context=finding.description,
                    severity="critical",
                    suggested_action="AI-detected critical pattern — requires human review",
                )
                escalations.append(esc)

        return escalations

    # ─── Cross-Agent Communication ─────────────────────────────────

    def _send_cross_agent_updates(self, findings: list[Finding]):
        """Send relevant findings to other agents via A2A protocol."""

        # Check if there are bottleneck/capacity issues → alert Support
        bottleneck_findings = [f for f in findings if f.category == "bottleneck"]
        if bottleneck_findings:
            send_alert(
                "ops", "support",
                f"High task backlog detected — {len(bottleneck_findings)} bottleneck(s) may impact ticket resolution SLAs",
                severity="high",
                metadata={"bottleneck_count": len(bottleneck_findings)},
            )

        # Overdue tasks → alert Sales (may affect client timelines)
        overdue_findings = [f for f in findings if f.category == "task_overdue"]
        if overdue_findings:
            send_alert(
                "ops", "sales",
                f"{len(overdue_findings)} task(s) overdue while in-progress — this may affect client delivery timelines",
                severity="high",
                metadata={"overdue_count": len(overdue_findings)},
            )

        # Capacity issues → alert Finance (may need contractor budget)
        capacity_findings = [f for f in findings if f.category == "capacity"]
        if capacity_findings:
            send_alert(
                "ops", "finance",
                f"Resource overallocation detected for {len(capacity_findings)} member(s) — may require additional contractor budget",
                severity="medium",
                metadata={"overallocated_count": len(capacity_findings)},
            )

        # Sprint at risk → broadcast to all
        risk_findings = [f for f in findings if f.category == "velocity" and "risk" in f.title.lower()]
        if risk_findings:
            send_alert(
                "ops", "sales",
                "Current sprint at risk — product delivery may be delayed",
                severity="high",
            )
            send_info(
                "ops", "finance",
                "Sprint velocity below target — resource costs may increase if deadline extension needed",
            )

    # ─── Status & Data Access ──────────────────────────────────────

    def get_status(self) -> dict:
        """Get the current agent status."""
        return {
            "agent_id": self.AGENT_ID,
            "name": self.NAME,
            "role": self.ROLE,
            "status": self.status,
            "current_action": self.current_action,
            "scan_count": self.scan_count,
            "last_scan": self.last_scan.isoformat() if self.last_scan else None,
            "total_findings": len(self.findings),
            "total_alerts": len(self.alerts),
            "total_escalations": len(self.escalations),
            "pending_escalations": len([e for e in self.escalations if e.status == "pending"]),
            "gemini_enabled": self._gemini_client is not None,
        }

    def get_findings(self, limit: int = 50) -> list[dict]:
        """Get recent findings."""
        return [f.model_dump() for f in self.findings[-limit:][::-1]]

    def get_alerts(self, limit: int = 30) -> list[dict]:
        """Get recent alerts."""
        return [a.model_dump() for a in self.alerts[-limit:][::-1]]

    def get_escalations(self) -> list[dict]:
        """Get all escalations."""
        return [e.model_dump() for e in self.escalations[::-1]]

    def get_metrics(self) -> dict:
        """Get ops metrics for the dashboard."""
        stats = task_store.get_summary_stats()
        return {
            "summary": stats,
            "pipeline": task_store.get_pipeline_distribution(),
            "current_sprint": task_store.get_current_sprint().model_dump() if task_store.get_current_sprint() else None,
            "overdue_in_progress": [
                {
                    "id": t.id,
                    "title": t.title,
                    "assignee": t.assignee,
                    "team": t.team,
                    "days_allotted": t.days_allotted,
                    "elapsed_days": t.elapsed_days,
                    "days_overdue": t.days_overdue,
                }
                for t in task_store.get_overdue_in_progress()
            ],
            "blocked_tasks": [
                {"id": t.id, "title": t.title, "assignee": t.assignee, "team": t.team}
                for t in task_store.get_blocked_tasks()
            ],
        }

    def resolve_escalation(self, escalation_id: str, notes: str = "") -> bool:
        """Resolve an escalation."""
        for esc in self.escalations:
            if esc.id == escalation_id:
                esc.status = "resolved"
                esc.resolved_at = datetime.now()
                ops_logger.info(f"✅ Escalation resolved: {esc.title}")
                return True
        return False

    def dismiss_escalation(self, escalation_id: str) -> bool:
        """Dismiss an escalation."""
        for esc in self.escalations:
            if esc.id == escalation_id:
                esc.status = "dismissed"
                ops_logger.info(f"❌ Escalation dismissed: {esc.title}")
                return True
        return False

    # ─── A2A Message Handler ──────────────────────────────────────

    def handle_a2a_message(self, message):
        """Handle incoming A2A messages from other agents."""
        ops_logger.info(f"📩 Received A2A message from {message.from_agent}: {message.content[:80]}")
        # For now, log it. Future: take action based on message type
        self.findings.append(Finding(
            agent_id=self.AGENT_ID,
            type="a2a_received",
            title=f"Message from {message.from_agent}: {message.content[:50]}",
            description=message.content,
            severity=message.severity,
            category="communication",
        ))


# Singleton
ops_agent = OpsAgent()
