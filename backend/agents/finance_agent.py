"""
Finance Agent — Profitability Protection

The core AI agent responsible for:
1. Tier 1: Cloud/API cost spikes (Daily/Weekly baselines)
2. Tier 2: Subscription leaks (Unused seats)
3. Tier 3: Monthly budget baseline deviations
4. Invoice Risk: Flags bounced/overdue invoices -> A2A to Sales
5. Profit Risk: Flags extended project times -> A2A to Ops
"""

import asyncio
from datetime import datetime
from pydantic import BaseModel, Field
from google import genai
from ..core.logger import engine_logger
from ..core.config import settings
from ..a2a.router import send_alert, send_info
from ..data.finance_store import finance_store, Invoice, CloudSpend, Subscription
from ..data.task_store import task_store


class Alert(BaseModel):
    id: str
    agent_id: str
    category: str
    title: str
    description: str
    severity: str = Field(..., description="'critical', 'high', 'medium', 'low', 'info'")
    metadata: dict = {}
    timestamp: datetime = Field(default_factory=datetime.now)


class Escalation(BaseModel):
    id: str
    agent_id: str
    title: str
    context: str
    status: str = "pending"
    created_at: datetime = Field(default_factory=datetime.now)
    resolved_at: datetime | None = None


class FinanceAgent:
    AGENT_ID = "finance"

    def __init__(self):
        self.findings: list[Alert] = []
        self.alerts: list[Alert] = []
        self.escalations: list[Escalation] = []
        self.last_scan: datetime | None = None
        self.status = "idle"
        self.current_action = "Monitoring Cash Flow"
        self._running = False

        if settings.GEMINI_API_KEY:
            self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
            self._model_name = "gemini-2.5-flash"
        else:
            self._gemini_client = None

    async def initialize(self):
        """Mock initialize to conform to agent interface."""
        engine_logger.info("Initializing Finance Agent...")
        self.status = "monitoring"
        engine_logger.info("✅ Finance Agent initialized and ready")

    async def start_monitoring(self):
        """Start the continuous monitoring loop."""
        self._running = True
        interval = getattr(settings, "FINANCE_SCAN_INTERVAL", 60)
        engine_logger.info(f"Starting Finance monitoring loop (interval: {interval}s)")

        while self._running:
            await self.run_scan()
            await asyncio.sleep(interval)

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self._running = False
        self.status = "idle"
        self.current_action = "Monitoring paused"
        engine_logger.info("Finance monitoring stopped")

    # ═══════════════════════════════════════════════════════════
    #  CORE SCAN LOOP
    # ═══════════════════════════════════════════════════════════

    async def run_scan(self):
        """Execute a full financial health check."""
        self.status = "investigating"
        engine_logger.info("💰 ═══ FINANCE SCAN STARTED ═══")

        self.current_action = "Checking Tier 1 Spikes (Cloud)"
        await asyncio.sleep(0.5)
        self._analyze_cloud_spend()

        self.current_action = "Hunting Subscriptions Leaks (Tier 2)"
        await asyncio.sleep(0.5)
        self._analyze_subscriptions()

        self.current_action = "Reviewing Outstanding Invoices"
        await asyncio.sleep(0.5)
        self._analyze_invoices()

        self.current_action = "Matching Budgets against Ops Performance"
        await asyncio.sleep(0.5)
        self._analyze_ops_profitability()

        if self._gemini_client:
            self.current_action = "Generating AI Financial Strategy"
            await self._generate_ai_cashflow_summary()

        self.last_scan = datetime.now()
        self.status = "monitoring"
        self.current_action = "Monitoring Cash Flow"
        engine_logger.info("💰 ═══ FINANCE SCAN COMPLETE ═══")
        
        return {
            "status": "success",
            "findings_count": len(self.findings),
            "alerts_count": len(self.alerts)
        }

    # ═══════════════════════════════════════════════════════════
    #  TIER 1 (SPIKES) & TIER 3 (BUDGETS) — CLOUD SPEND
    # ═══════════════════════════════════════════════════════════

    def _analyze_cloud_spend(self):
        """Analyze cloud infrastructure costs against strict baseline rules."""
        cloud_data = finance_store.get_cloud_spend()

        for provider, data in cloud_data.items():
            # TIER 1 - Short term spikes
            daily_spike = data.today_spend > (data.yesterday_spend * 2)
            weekly_spike = data.this_week_spend > (data.last_week_avg * 1.30)
            
            # TIER 3 - Monthly Budget deviations
            budget_blown = data.current_month_spend > (data.monthly_budget * 1.10)

            if daily_spike or weekly_spike:
                pct_increase = ((data.this_week_spend - data.last_week_avg) / data.last_week_avg) * 100
                msg = f"{provider} spend increased {pct_increase:.0f}% compared to last week average — potential infrastructure anomaly."
                
                finding = Alert(
                    id=f"find_{datetime.now().timestamp()}",
                    agent_id=self.AGENT_ID, category="infra_spike",
                    title=f"💸 Cloud Cost Spike: {provider}",
                    description=msg, severity="high"
                )
                self.findings.append(finding)
                self.alerts.append(finding)
                engine_logger.warning(f"🚨 TIER 1 ALERT: {msg}")

                # Alert Ops team about potential infinite loop / abuse
                send_alert(
                    from_agent=self.AGENT_ID, to_agent="ops",
                    content=f"Cloud anomaly detected: {provider} billing spiked {pct_increase:.0f}%. Check infrastructure for misconfig or infinite loops immediately.",
                    severity="high"
                )

            elif budget_blown:
                msg = f"Monthly {provider} spend exceeded budget by {(data.current_month_spend / data.monthly_budget * 100 - 100):.0f}% — margin risk."
                finding = Alert(
                    id=f"find_{datetime.now().timestamp()}",
                    agent_id=self.AGENT_ID, category="budget_blown",
                    title=f"⚠️ Budget Alert: {provider}",
                    description=msg, severity="medium"
                )
                self.findings.append(finding)
                self.alerts.append(finding)

    # ═══════════════════════════════════════════════════════════
    #  TIER 2 — LEAKS (SUBSCRIPTIONS)
    # ═══════════════════════════════════════════════════════════

    def _analyze_subscriptions(self):
        """Detect unused software seats and slow drains."""
        subs = finance_store.get_all_subscriptions()

        for sub in subs:
            unused_seats = sub.total_seats - sub.active_seats
            if unused_seats > 0 and sub.last_login_avg_days > 30:
                leak_cost_monthly = unused_seats * sub.cost_per_seat
                leak_cost_yearly = leak_cost_monthly * 12
                
                msg = f"{unused_seats} {sub.service} subscriptions unused for >30 days — ₹{leak_cost_yearly:,.0f}/year potential savings."
                finding = Alert(
                    id=f"find_{datetime.now().timestamp()}",
                    agent_id=self.AGENT_ID, category="saas_leak",
                    title=f"💧 Subscription Leak: {sub.service}",
                    description=msg, severity="medium"
                )
                self.findings.append(finding)
                engine_logger.info(f"🔎 LEAK: {msg}")
                # AI behavior requirement: Provide recommendation not just problem
                self._escalate_financial_issue(
                    title=f"Cancel unused {sub.service} seats",
                    context=f"Problem: {sub.service} has {unused_seats} inactive users.\nFix: Cancel these seats.\nImpact: Save ₹{leak_cost_monthly:,.0f}/mo (₹{leak_cost_yearly:,.0f}/year)."
                )

    # ═══════════════════════════════════════════════════════════
    #  INVOICES & CROSS-AGENT SALES REVENUE PROTECTION
    # ═══════════════════════════════════════════════════════════

    def _analyze_invoices(self):
        """Track outstanding revenue. Block sales upsells on critical defaults."""
        invoices = finance_store.get_overdue_invoices()

        for inv in invoices:
            if inv.status == "bounced" or inv.days_overdue > 30:
                msg = f"Client {inv.client_name} payment of ₹{inv.amount:,.0f} is deeply overdue/bounced. Flagging as High Credit Risk."
                
                finding = Alert(
                    id=f"find_{datetime.now().timestamp()}",
                    agent_id=self.AGENT_ID, category="revenue_risk",
                    title=f"🛑 High Credit Risk: {inv.client_name}",
                    description=msg, severity="critical"
                )
                self.findings.append(finding)
                self.alerts.append(finding)
                engine_logger.warning(f"🚨 CRITICAL: {msg}")
                
                # A2A Message to Sales: "Block Upsell"
                send_alert(
                    from_agent=self.AGENT_ID, to_agent="sales",
                    content=f"Client {inv.client_name} unpaid for {inv.days_overdue} days. Pause ALL upselling efforts until payment clears. Account flagged as high credit risk.",
                    severity="critical"
                )
                
            elif 7 < inv.days_overdue <= 30:
                # Moderate risk
                send_alert(
                    from_agent=self.AGENT_ID, to_agent="sales",
                    content=f"Client {inv.client_name} payment pending ({inv.days_overdue} days). Proceed with caution on new deals. Focus on payment follow-up.",
                    severity="medium"
                )

    # ═══════════════════════════════════════════════════════════
    #  OPS PROFITABILITY CROSS-AGENT SUPERVISION
    # ═══════════════════════════════════════════════════════════

    def _analyze_ops_profitability(self):
        """Cross-checking Ops tasks against timelines to see if contractor/engineer run rate kills margins."""
        # Grab strictly "in_progress" tasks from Ops data store
        active_tasks = task_store.get_tasks_by_status("in_progress")
        
        for task in active_tasks:
            # If timeline exceeds plan by >50%, it's a profitability risk.
            if task.elapsed_days > (task.days_allotted * 1.5):
                msg = f"Project '{task.title}' running {(task.elapsed_days / task.days_allotted * 100 - 100):.0f}% longer than scoped. Profitability at risk due to extended execution hours."
                finding = Alert(
                    id=f"find_{datetime.now().timestamp()}",
                    agent_id=self.AGENT_ID, category="margin_risk",
                    title=f"📉 Margin Risk: {task.title}",
                    description=msg, severity="high"
                )
                self.findings.append(finding)
                
                # A2A Message to Ops
                send_alert(
                    from_agent=self.AGENT_ID, to_agent="ops",
                    content=f"Project '{task.title}' efficiency severely degraded. Review scope/process immediately. Margins shrinking rapidly.",
                    severity="high"
                )

    # ═══════════════════════════════════════════════════════════
    #  AI SUMMARY & EMAIL GENERATION
    # ═══════════════════════════════════════════════════════════

    async def _generate_ai_cashflow_summary(self):
        if not self._gemini_client:
            return

        try:
            summary = finance_store.get_financial_summary()
            
            prompt = f"""
            You are the deeply analytical, calm, and conservative Finance AI Agent for a company.
            You exist to maximize profitability and minimize waste. You never panic, but you are strict about cash flow.
            
            Current state:
            - Monthly Burn Rate: ₹{summary['monthly_burn_rate']}
            - Cash Balance: ₹{summary['cash_balance']}
            - Runway: {summary['runway_months']} months
            - Overdue Receivables: ₹{summary['overdue_receivables']}
            
            Generate a 2-3 sentence internal memo summarizing our current risk profile and one strategic move we should make right now to protect runway.
            Tone: Calm, conservative, data-driven. Do NOT use markdown.
            """
            
            response = self._gemini_client.models.generate_content(
                model=self._model_name,
                contents=prompt,
            )
            
            finding = Alert(
                id=f"ai_{datetime.now().timestamp()}",
                agent_id=self.AGENT_ID, category="ai_summary",
                title="🧠 Financial Runway Strategy",
                description=response.text[:250] + "..." if len(response.text) > 250 else response.text,
                severity="info"
            )
            self.findings.append(finding)
            
        except Exception as e:
            engine_logger.error(f"Finance AI Generation failed: {e}")

    # ═══════════════════════════════════════════════════════════
    #  UTILITIES
    # ═══════════════════════════════════════════════════════════

    def _escalate_financial_issue(self, title: str, context: str):
        esc = Escalation(
            id=f"esc-fin-{datetime.now().strftime('%H%M%S')}",
            agent_id=self.AGENT_ID,
            title=title,
            context=context
        )
        self.escalations.append(esc)

    def get_status(self) -> dict:
        summary = finance_store.get_financial_summary()
        return {
            "status": self.status,
            "current_action": self.current_action,
            "last_scan": self.last_scan.isoformat() if self.last_scan else None,
            "runway_months": summary["runway_months"],
            "total_findings": len(self.findings),
            "escalations_count": len([e for e in self.escalations if e.status == 'pending']),
        }

    def get_metrics(self) -> dict:
        return finance_store.get_financial_summary()

    def get_findings(self, limit: int = 50) -> list[dict]:
        return [f.model_dump() for f in self.findings[-limit:][::-1]]

    def get_alerts(self, limit: int = 30) -> list[dict]:
        return [a.model_dump() for a in self.alerts[-limit:][::-1]]

    def get_escalations(self) -> list[dict]:
        return [e.model_dump() for e in self.escalations[::-1]]


finance_agent = FinanceAgent()
