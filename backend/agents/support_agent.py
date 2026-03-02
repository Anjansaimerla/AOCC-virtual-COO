"""
Support Agent — Customer Support Monitor

The core AI agent responsible for:
1. SLA monitoring (at-risk and breached tickets)
2. Stagnation detection (unresolved tickets without recent activity)
3. Priority intelligence (identifying high-impact issues for VIPs)
4. Churn risk detection (AI analysis of customer frustration)
5. Operational bottleneck detection (repeated issues suggesting systemic problems)
6. Cross-agent communication (signals to Sales and Ops)
7. Escalation to human leads
"""

import asyncio
from datetime import datetime
from typing import Optional

from google import genai

from ..core.config import settings
from ..core.logger import support_logger
from ..data.ticket_store import ticket_store
from ..schemas.finding import Finding
from ..schemas.alert import Alert, Escalation
from ..a2a.router import send_alert, send_info


class SupportAgent:
    """Autonomous support monitoring agent."""

    AGENT_ID = "support"
    NAME = "Support Agent"
    ROLE = "Support Monitor"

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
        support_logger.info("Initializing Support Agent...")
        self.status = "monitoring"
        self.current_action = "Loading ticket store..."

        # Initialize data
        ticket_store.initialize()

        # Initialize Gemini if key is available
        if settings.has_gemini_key:
            try:
                self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
                support_logger.info("✅ Gemini AI connected successfully")
            except Exception as e:
                support_logger.warning(f"⚠️  Gemini init failed: {e}. Running rule-based only.")
                self._gemini_client = None
        else:
            support_logger.info("ℹ️  No Gemini API key. Running in rule-based mode only.")

        self.current_action = "Ready — monitoring support tickets"
        support_logger.info("✅ Support Agent initialized and ready")

    # ─── Main Scan Loop ────────────────────────────────────────────

    async def start_monitoring(self):
        """Start the continuous monitoring loop."""
        self._running = True
        support_logger.info(f"Starting monitoring loop (interval: {settings.OPS_SCAN_INTERVAL}s)")

        while self._running:
            await self.run_scan()
            await asyncio.sleep(settings.OPS_SCAN_INTERVAL) # Use same interval as Ops for consistency

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self._running = False
        self.status = "idle"
        self.current_action = "Monitoring paused"
        support_logger.info("Monitoring stopped")

    # ─── Full Scan ─────────────────────────────────────────────────

    async def run_scan(self) -> dict:
        """Run a complete support scan."""
        self.status = "monitoring"
        self.scan_count += 1
        self.last_scan = datetime.now()
        scan_findings: list[Finding] = []
        scan_alerts: list[Alert] = []

        support_logger.info(f"═══ SUPPORT SCAN #{self.scan_count} STARTED ═══")

        # 1. SLA Monitoring
        self.current_action = "Monitoring SLAs..."
        sla_findings, sla_alerts = self._check_slas()
        scan_findings.extend(sla_findings)
        scan_alerts.extend(sla_alerts)

        # 2. Stagnation Detection
        self.current_action = "Detecting stagnant tickets..."
        stagnant_findings = self._check_stagnation()
        scan_findings.extend(stagnant_findings)

        # 3. Priority Intelligence (VIP/Critical)
        self.current_action = "Analyzing priority items..."
        priority_findings, priority_alerts = self._check_priority_intelligence()
        scan_findings.extend(priority_findings)
        scan_alerts.extend(priority_alerts)

        # 4. AI reasoning (if Gemini is available)
        if self._gemini_client:
            self.status = "investigating"
            self.current_action = "Running AI trend analysis..."
            ai_findings = await self._run_ai_analysis()
            scan_findings.extend(ai_findings)

        # 5. Escalate critical findings
        self.current_action = "Processing escalations..."
        new_escalations = self._process_escalations(scan_findings, scan_alerts)

        # 6. Cross-agent communication
        self.current_action = "Communicating with Sales & Ops agents..."
        self._send_cross_agent_updates(scan_findings)

        # Store results
        self.findings.extend(scan_findings)
        self.alerts.extend(scan_alerts)
        self.escalations.extend(new_escalations)

        # Trim old data
        self.findings = self.findings[-200:]
        self.alerts = self.alerts[-100:]

        self.status = "monitoring"
        self.current_action = "Monitoring — awaiting next scan"

        support_logger.info(
            f"═══ SUPPORT SCAN #{self.scan_count} COMPLETE ═══ "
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

    def _check_slas(self) -> tuple[list[Finding], list[Alert]]:
        """Check for breached or at-risk SLAs."""
        findings = []
        alerts = []
        
        # Breached
        breached = ticket_store.get_sla_breaches()
        for ticket in breached:
            finding = Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"SLA BREACHED: Ticket {ticket.id}",
                description=(
                    f"Ticket '{ticket.id}' has breached its SLA. "
                    f"Customer: {ticket.customer_id} ({ticket.customer_tier} tier). "
                    f"Issue: {ticket.issue_type}. Assigned to: {ticket.assigned_owner or 'Unassigned'}."
                ),
                severity="critical" if ticket.customer_tier == "VIP" else "high",
                category="sla_breach",
                data={"ticket_id": ticket.id, "customer_id": ticket.customer_id, "tier": ticket.customer_tier}
            )
            findings.append(finding)
            
            alert = Alert(
                agent_id=self.AGENT_ID,
                title=f"🚨 SLA BREACH: {ticket.id}",
                description=f"Standard support time exceeded for {ticket.customer_id}.",
                severity="critical" if ticket.customer_tier == "VIP" else "high",
                category="sla_breach",
                assignee=ticket.assigned_owner,
                metadata={"ticket_id": ticket.id}
            )
            alerts.append(alert)

        # At Risk
        at_risk = ticket_store.get_sla_at_risk()
        for ticket in at_risk:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"SLA AT RISK: Ticket {ticket.id}",
                description=f"Ticket '{ticket.id}' will breach SLA in less than 4 hours.",
                severity="medium",
                category="sla_risk",
                data={"ticket_id": ticket.id}
            ))

        return findings, alerts

    def _check_stagnation(self) -> list[Finding]:
        """Check for tickets with no recent activity."""
        findings = []
        stagnant = ticket_store.get_stagnant_tickets()
        
        for ticket in stagnant:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                title=f"Stagnant Ticket: {ticket.id}",
                description=f"No activity on ticket '{ticket.id}' for over 24 hours.",
                severity="medium",
                category="stagnation",
                data={"ticket_id": ticket.id, "last_updated": ticket.last_updated.isoformat()}
            ))
            
        return findings

    def _check_priority_intelligence(self) -> tuple[list[Finding], list[Alert]]:
        """Identify high-impact tickets (VIP or Critical severity)."""
        findings = []
        alerts = []
        unresolved = ticket_store.get_unresolved_tickets()
        
        for ticket in unresolved:
            if ticket.customer_tier == "VIP" or ticket.severity == "critical":
                findings.append(Finding(
                    agent_id=self.AGENT_ID,
                    type="rule_based",
                    title=f"Priority Attention: {ticket.id}",
                    description=f"High-impact ticket for {ticket.customer_tier} customer. Severity: {ticket.severity}.",
                    severity="high",
                    category="priority",
                    data={"ticket_id": ticket.id, "customer_tier": ticket.customer_tier, "severity": ticket.severity}
                ))
                
                if ticket.severity == "critical":
                    alerts.append(Alert(
                        agent_id=self.AGENT_ID,
                        title=f"⚠️ CRITICAL TICKET: {ticket.id}",
                        description=f"Critical issue detected for {ticket.customer_id}.",
                        severity="high",
                        category="priority_ticket",
                        assignee=ticket.assigned_owner,
                        metadata={"ticket_id": ticket.id}
                    ))
        
        return findings, alerts

    # ─── AI Reasoning ──────────────────────────────────────────────

    async def _run_ai_analysis(self) -> list[Finding]:
        """Use Gemini to analyze support data for churn risk and operational bottlenecks."""
        if not self._gemini_client:
            return []

        findings = []
        stats = ticket_store.get_summary_stats()
        tickets = ticket_store.get_unresolved_tickets()

        prompt = f"""You are an AI Support Agent analyzing support ticket data.
Analyze the following support data and identify CHURN RISKS or OPERATIONAL BOTTLENECKS.
Focus on VIP customers and repeated issue types.

CURRENT SUPPORT DATA:
- Total tickets: {stats['total_tickets']}
- Unresolved: {stats['unresolved']}
- SLA Breached: {stats['sla_breached']}
- SLA At Risk: {stats['sla_at_risk']}
- Stagnant: {stats['stagnant']}
- VIP Customers impacted: {stats['vip_count']}

UNRESOLVED TICKETS:
{chr(10).join(f'- {t.id}: {t.issue_type}, {t.severity}, {t.customer_tier} tier, Last Update: {t.last_updated}' for t in tickets[:10])}

For each insight provide:
1. A short title (max 10 words)
2. A detailed description (2-3 sentences). Identify if it's a Churn Risk (affecting Sales) or a Bottleneck (affecting Ops).
3. Severity: critical, high, medium, or low
4. Category: churn_risk, bottleneck, trend, or sla_pattern

Format each insight as:
TITLE: <title>
DESCRIPTION: <description>
SEVERITY: <severity>
CATEGORY: <category>
---"""

        try:
            support_logger.info("🧠 Querying Gemini for support trend analysis...")
            response = self._gemini_client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )

            text = response.text
            insights = text.split("---")

            for insight_text in insights:
                insight_text = insight_text.strip()
                if not insight_text or "TITLE:" not in insight_text:
                    continue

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
                        category=lines.get("category", "trend"),
                        ai_generated=True,
                        data={"raw_response": insight_text},
                    )
                    findings.append(finding)
                    support_logger.info(f"🧠 AI Insight: {lines['title']}")

        except Exception as e:
            support_logger.error(f"Gemini AI analysis failed: {e}")

        return findings

    # ─── Escalation ────────────────────────────────────────────────

    def _process_escalations(self, findings: list[Finding], alerts: list[Alert]) -> list[Escalation]:
        """Create escalations for items requiring human intervention."""
        escalations = []

        # Escalate SLA breaches for VIP customers or high severity
        for alert in alerts:
            if alert.severity in ("critical", "high"):
                esc = Escalation(
                    agent_id=self.AGENT_ID,
                    title=alert.title,
                    context=alert.description,
                    severity=alert.severity,
                    suggested_action="Immediate response required; SLA breached or critical impact.",
                    assignee="Senior Support Lead",
                    task_id=alert.task_id,
                )
                escalations.append(esc)
                support_logger.warning(f"⬆️ ESCALATED: {alert.title}")

        return escalations

    # ─── Cross-Agent Communication ─────────────────────────────────

    def _send_cross_agent_updates(self, findings: list[Finding]):
        """Communicate signals to Sales and Ops agents."""
        
        # Churn Risks -> Sales
        churn_findings = [f for f in findings if "churn" in f.description.lower() or f.category == "churn_risk"]
        for f in churn_findings:
            send_alert(
                "support", "sales",
                f"Customer experience alert: {f.title} — possible churn risk.",
                severity=f.severity,
                metadata={"finding_id": f.id}
            )

        # Bottlenecks -> Ops
        bottleneck_findings = [f for f in findings if "bottleneck" in f.description.lower() or f.category == "bottleneck"]
        for f in bottleneck_findings:
            send_alert(
                "support", "ops",
                f"Operational bottleneck detected via support trends: {f.title}.",
                severity=f.severity,
                metadata={"finding_id": f.id}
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
            "gemini_enabled": self._gemini_client is not None,
        }

    def handle_a2a_message(self, message):
        """Handle incoming A2A messages."""
        support_logger.info(f"📩 Received A2A message from {message.from_agent}: {message.content[:80]}")
        self.findings.append(Finding(
            agent_id=self.AGENT_ID,
            type="a2a_received",
            title=f"Signal from {message.from_agent}",
            description=message.content,
            severity=message.severity,
            category="communication",
        ))

# Singleton
support_agent = SupportAgent()
