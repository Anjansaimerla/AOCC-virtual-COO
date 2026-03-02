"""
Sales Agent — Revenue Intelligence

The core AI agent responsible for:
1. Lead Intelligence (priority scoring + next best action)
2. Follow-up Engine (missed detection + suggested messages + escalation)
3. Pipeline Risk Detection (stagnant deals + high-value ignored + drop-off)
4. Action Recommendation (specific, actionable advice — not generic)

Design rules:
- Agent does NOT manage delivery or execution (that's Ops).
- Agent queries SalesStore — never touches data directly.
- Communicates with Ops via A2A signals — never calls Ops logic directly.
"""

import asyncio
from datetime import datetime
from typing import Optional

from google import genai

from ..core.config import settings
from ..core.logger import sales_logger
from ..data.sales_store import sales_store
from ..schemas.finding import Finding
from ..schemas.alert import Alert, Escalation
from ..a2a.events import (
    emit_deal_closed,
    emit_technical_blocker,
    emit_prioritize_feature,
    emit_deal_at_risk,
)


class SalesAgent:
    """Autonomous sales monitoring agent — Revenue Intelligence."""

    AGENT_ID = "sales"
    NAME = "Sales Agent"
    ROLE = "Revenue Intelligence"

    def __init__(self):
        self.status: str = "idle"  # idle | monitoring | scanning | escalating
        self.findings: list[Finding] = []
        self.alerts: list[Alert] = []
        self.escalations: list[Escalation] = []
        self.recommendations: list[dict] = []
        self.last_scan: Optional[datetime] = None
        self.scan_count: int = 0
        self._monitoring: bool = False
        self._gemini_client = None

    # ─── Lifecycle ─────────────────────────────────────────────

    async def initialize(self):
        """Set up the agent: load data, initialize Gemini."""
        sales_logger.info("Initializing Sales Agent...")

        # Verify data store is loaded
        stats = sales_store.get_summary_stats()
        sales_logger.info(
            f"Data loaded — {stats['total_leads']} leads, "
            f"{stats['active_deals']} active deals, "
            f"₹{stats['pipeline_value']:,.0f} pipeline value"
        )

        # Initialize Gemini
        if settings.has_gemini_key:
            try:
                self._gemini_client = genai.Client(api_key=settings.GEMINI_API_KEY)
                sales_logger.info(f"Gemini AI enabled ({settings.GEMINI_MODEL})")
            except Exception as e:
                sales_logger.warning(f"Gemini init failed: {e}. Running rule-based only.")
        else:
            sales_logger.warning("No Gemini API key — running rule-based only.")

        self.status = "ready"
        sales_logger.info("✅ Sales Agent ready")

    async def start_monitoring(self):
        """Start the continuous monitoring loop."""
        self._monitoring = True
        self.status = "monitoring"
        while self._monitoring:
            await asyncio.sleep(settings.SALES_SCAN_INTERVAL)
            if self._monitoring:
                await self.run_scan()

    def stop_monitoring(self):
        """Stop the monitoring loop."""
        self._monitoring = False
        self.status = "idle"
        sales_logger.info("Sales Agent monitoring stopped")

    # ─── Core Scan ─────────────────────────────────────────────

    async def run_scan(self):
        """Run a complete sales intelligence scan — the core agent action."""
        self.status = "scanning"
        self.scan_count += 1
        scan_start = datetime.now()
        sales_logger.info(f"━━━ Scan #{self.scan_count} started ━━━")

        scan_findings: list[Finding] = []
        scan_alerts: list[Alert] = []
        scan_recommendations: list[dict] = []

        try:
            # 1. Lead Intelligence
            lead_findings, lead_alerts, lead_recs = self._analyze_leads()
            scan_findings.extend(lead_findings)
            scan_alerts.extend(lead_alerts)
            scan_recommendations.extend(lead_recs)

            # 2. Follow-up Engine
            fu_findings, fu_alerts, fu_recs = self._analyze_followups()
            scan_findings.extend(fu_findings)
            scan_alerts.extend(fu_alerts)
            scan_recommendations.extend(fu_recs)

            # 3. Pipeline Risk Detection
            pipe_findings, pipe_alerts, pipe_recs = self._analyze_pipeline()
            scan_findings.extend(pipe_findings)
            scan_alerts.extend(pipe_alerts)
            scan_recommendations.extend(pipe_recs)

            # 4. AI-powered analysis (if Gemini available)
            if self._gemini_client:
                ai_recs = await self._run_ai_analysis()
                scan_recommendations.extend(ai_recs)

            # Store results
            self.findings.extend(scan_findings)
            self.alerts.extend(scan_alerts)
            self.recommendations = scan_recommendations  # Latest only
            self.last_scan = datetime.now()

            # 5. Process escalations
            self._process_escalations(scan_findings, scan_alerts)

            # 6. Emit A2A signals
            self._emit_signals()

            elapsed = (datetime.now() - scan_start).total_seconds()
            sales_logger.info(
                f"━━━ Scan #{self.scan_count} complete "
                f"({elapsed:.1f}s) — "
                f"{len(scan_findings)} findings, "
                f"{len(scan_alerts)} alerts, "
                f"{len(scan_recommendations)} recommendations ━━━"
            )

        except Exception as e:
            sales_logger.error(f"Scan failed: {e}")
        finally:
            self.status = "monitoring"

        return {
            "scan_number": self.scan_count,
            "findings": len(scan_findings),
            "alerts": len(scan_alerts),
            "recommendations": len(scan_recommendations),
        }

    # ═══════════════════════════════════════════════════════════
    #  CAPABILITY 1: Lead Intelligence
    # ═══════════════════════════════════════════════════════════

    def _analyze_leads(self) -> tuple[list[Finding], list[Alert], list[dict]]:
        """Score leads, detect neglected ones, recommend next actions."""
        findings = []
        alerts = []
        recommendations = []

        # Hot leads — flag for immediate attention
        hot_leads = sales_store.get_hot_leads()
        if hot_leads:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                category="lead_intelligence",
                title=f"🔥 {len(hot_leads)} Hot Leads Detected",
                description=", ".join(f"{l.company_name} (score {l.score})" for l in hot_leads),
                severity="high",
                data={"lead_ids": [l.id for l in hot_leads]},
            ))

            for lead in hot_leads:
                action = self._get_lead_action(lead)
                recommendations.append({
                    "type": "lead_action",
                    "target_id": lead.id,
                    "target_name": lead.company_name,
                    "priority": "high",
                    "action": action,
                    "reason": f"Hot lead (score {lead.score}) — {lead.industry} — {lead.source} source",
                })

        # Neglected leads
        neglected = sales_store.get_neglected_leads()
        if neglected:
            for lead in neglected:
                severity = "high" if lead.score >= 70 else "medium"
                findings.append(Finding(
                    agent_id=self.AGENT_ID,
                    type="rule_based",
                    category="lead_intelligence",
                    title=f"😴 Neglected Lead: {lead.company_name}",
                    description=(
                        f"{lead.contact_name} ({lead.contact_role}) hasn't been contacted "
                        f"in {lead.days_since_contact} days. Score: {lead.score}."
                    ),
                    severity=severity,
                    data={"lead_id": lead.id, "days_since_contact": lead.days_since_contact},
                ))

                if lead.score >= 60:
                    alerts.append(Alert(
                        agent_id=self.AGENT_ID,
                        category="neglected_lead",
                        title=f"Lead going cold: {lead.company_name}",
                        description=(
                            f"{lead.contact_name} ({lead.contact_role}) — "
                            f"score {lead.score}, no contact for {lead.days_since_contact} days. "
                            f"Re-engage immediately."
                        ),
                        severity=severity,
                        metadata={"lead_id": lead.id},
                    ))

                action = self._get_neglected_lead_action(lead)
                recommendations.append({
                    "type": "lead_recovery",
                    "target_id": lead.id,
                    "target_name": lead.company_name,
                    "priority": severity,
                    "action": action,
                    "reason": f"No contact for {lead.days_since_contact} days — lead at risk of going cold",
                })

        sales_logger.info(
            f"Lead Intelligence: {len(hot_leads)} hot, {len(neglected)} neglected"
        )
        return findings, alerts, recommendations

    def _get_lead_action(self, lead) -> str:
        """Generate specific next-best-action for a hot lead."""
        actions = {
            "SaaS": f"Schedule product demo with {lead.contact_name}. "
                     f"Prepare {lead.industry}-specific ROI calculator.",
            "Cloud Services": f"Send comparison sheet vs competitors. "
                               f"Offer free 14-day trial to {lead.contact_name}.",
            "Fintech": f"Share SOC2/compliance case study with {lead.contact_name}. "
                        f"Address regulatory concerns early.",
            "HealthTech": f"Send HIPAA compliance documentation to {lead.contact_name}. "
                           f"Offer security team walkthrough.",
            "AgriTech": f"Prepare simplified pricing for SMB. "
                         f"Offer pilot program to {lead.contact_name}.",
            "Logistics": f"Demo fleet tracking features to {lead.contact_name}. "
                          f"Show real-time GPS integration.",
            "EdTech": f"Share freemium tier details with {lead.contact_name}. "
                       f"Offer free onboarding support.",
            "Retail": f"Prepare POS analytics demo for {lead.contact_name}. "
                       f"Show multi-store dashboard.",
            "Defense": f"Share government compliance docs with {lead.contact_name}. "
                        f"Prepare for formal RFP process.",
            "Analytics": f"Schedule technical deep-dive with {lead.contact_name}. "
                          f"Demo ML pipeline integration.",
        }
        return actions.get(
            lead.industry,
            f"Send personalized follow-up to {lead.contact_name} with "
            f"industry-specific value proposition."
        )

    def _get_neglected_lead_action(self, lead) -> str:
        """Generate recovery action for a neglected lead."""
        days = lead.days_since_contact
        if days > 15:
            return (
                f"Send a short WhatsApp message to {lead.contact_name}: "
                f"'Hi {lead.contact_name.split()[0]}, we've added new features since we last spoke — "
                f"would love to give you a quick 5-min update. Worth a look?' "
                f"Keep it casual with social proof."
            )
        elif days > 10:
            return (
                f"Email {lead.contact_name} with a relevant case study from "
                f"the {lead.industry} space. Subject line: "
                f"'How [similar company] achieved 3x ROI in 90 days'."
            )
        else:
            return (
                f"Call {lead.contact_name} directly. Mention something specific "
                f"from your last conversation. Offer a quick 15-min check-in."
            )

    # ═══════════════════════════════════════════════════════════
    #  CAPABILITY 2: Follow-up Engine
    # ═══════════════════════════════════════════════════════════

    def _analyze_followups(self) -> tuple[list[Finding], list[Alert], list[dict]]:
        """Detect missed follow-ups, generate suggested messages."""
        findings = []
        alerts = []
        recommendations = []

        overdue = sales_store.get_overdue_followups()
        if not overdue:
            sales_logger.info("Follow-up Engine: No overdue follow-ups ✅")
            return findings, alerts, recommendations

        # Group by severity
        critical_overdue = [f for f in overdue if f.days_overdue >= 5]
        warning_overdue = [f for f in overdue if 2 <= f.days_overdue < 5]
        minor_overdue = [f for f in overdue if f.days_overdue < 2]

        findings.append(Finding(
            agent_id=self.AGENT_ID,
            type="rule_based",
            category="followup_engine",
            title=f"📋 {len(overdue)} Overdue Follow-ups",
            description=(
                f"{len(critical_overdue)} critical (5+ days), "
                f"{len(warning_overdue)} warning (2-4 days), "
                f"{len(minor_overdue)} minor (<2 days)"
            ),
            severity="critical" if critical_overdue else "high",
            data={"followup_ids": [f.id for f in overdue]},
        ))

        for fu in overdue:
            severity = (
                "critical" if fu.days_overdue >= 5
                else "high" if fu.days_overdue >= 2
                else "medium"
            )

            alerts.append(Alert(
                agent_id=self.AGENT_ID,
                category="overdue_followup",
                title=f"Missed {fu.action}: {fu.target_name}",
                description=(
                    f"{fu.owner} missed a {fu.action} with {fu.target_name} — "
                    f"{fu.days_overdue} day{'s' if fu.days_overdue != 1 else ''} overdue."
                ),
                severity=severity,
                metadata={
                    "followup_id": fu.id,
                    "owner": fu.owner,
                    "action": fu.action,
                    "days_overdue": fu.days_overdue,
                },
            ))

            # Generate specific action recommendation
            message = fu.suggested_message or self._generate_followup_suggestion(fu)
            recommendations.append({
                "type": "followup_action",
                "target_id": fu.target_id,
                "target_name": fu.target_name,
                "priority": severity,
                "owner": fu.owner,
                "action": f"Complete overdue {fu.action} — {fu.days_overdue} days late",
                "suggested_message": message,
                "reason": f"Follow-up with {fu.target_name} is {fu.days_overdue} days overdue",
            })

        sales_logger.info(
            f"Follow-up Engine: {len(overdue)} overdue "
            f"({len(critical_overdue)} critical)"
        )
        return findings, alerts, recommendations

    def _generate_followup_suggestion(self, fu) -> str:
        """Generate a suggested outreach message when none exists."""
        action_templates = {
            "email": (
                f"Subject: Quick follow-up — {fu.target_name}\n\n"
                f"Hi, just circling back on our previous conversation. "
                f"Would love to schedule a quick call this week. "
                f"We've had some exciting updates I think you'd find valuable."
            ),
            "call": (
                f"Call script: 'Hi, this is [name] from AOCC. "
                f"I wanted to follow up on our last discussion about {fu.target_name}. "
                f"Do you have 5 minutes to chat about next steps?'"
            ),
            "whatsapp": (
                f"Hi! 👋 Quick follow-up on {fu.target_name}. "
                f"Would love to share some updates — are you free for a quick call this week?"
            ),
            "demo": (
                f"Schedule a 30-min demo slot. Prepare {fu.target_name}-specific "
                f"use case. Include ROI metrics."
            ),
            "proposal": (
                f"Finalize and send proposal to {fu.target_name}. "
                f"Include pricing, timeline, and 3 client references."
            ),
        }
        return action_templates.get(fu.action, f"Follow up with {fu.target_name} regarding pending discussion.")

    # ═══════════════════════════════════════════════════════════
    #  CAPABILITY 3: Pipeline Risk Detection
    # ═══════════════════════════════════════════════════════════

    def _analyze_pipeline(self) -> tuple[list[Finding], list[Alert], list[dict]]:
        """Detect stagnant deals, high-value risks, and drop-off patterns."""
        findings = []
        alerts = []
        recommendations = []

        # Stagnant deals
        stagnant = sales_store.get_stagnant_deals()
        for deal in stagnant:
            severity = "critical" if deal.is_high_value else "high"
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                category="pipeline_risk",
                title=f"🛑 Stagnant Deal: {deal.title}",
                description=(
                    f"₹{deal.value:,.0f} deal stuck in '{deal.stage}' for "
                    f"{deal.days_in_stage} days. Owner: {deal.owner}."
                ),
                severity=severity,
                data={"deal_id": deal.id, "days_in_stage": deal.days_in_stage, "value": deal.value},
            ))

            alerts.append(Alert(
                agent_id=self.AGENT_ID,
                category="stagnant_deal",
                title=f"Deal stuck: {deal.title}",
                description=(
                    f"⚠️ ₹{deal.value:,.0f} deal inactive for {deal.days_in_stage} days "
                    f"— follow up recommended"
                ),
                severity=severity,
                metadata={"deal_id": deal.id, "owner": deal.owner},
            ))

            recommendations.append({
                "type": "deal_recovery",
                "target_id": deal.id,
                "target_name": deal.title,
                "priority": severity,
                "owner": deal.owner,
                "action": self._get_stagnant_deal_action(deal),
                "reason": f"Deal inactive for {deal.days_in_stage} days in '{deal.stage}' stage",
            })

        # At-risk deals (closing soon + issues)
        at_risk = sales_store.get_at_risk_deals()
        for deal in at_risk:
            if deal in stagnant:
                continue  # Already reported above
            days_to_close = (deal.expected_close_date - datetime.now()).days
            severity = "critical" if deal.is_high_value else "high"

            risk_reason = "Technical blocker" if deal.technical_blocker else f"Closing in {days_to_close} days, no recent activity"

            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                category="pipeline_risk",
                title=f"⚠️ At-Risk Deal: {deal.title}",
                description=(
                    f"₹{deal.value:,.0f} deal at risk. Reason: {risk_reason}. "
                    f"Owner: {deal.owner}."
                ),
                severity=severity,
                data={"deal_id": deal.id, "risk_reason": risk_reason, "value": deal.value},
            ))

            alerts.append(Alert(
                agent_id=self.AGENT_ID,
                category="at_risk_deal",
                title=f"Deal at risk: {deal.title}",
                description=(
                    f"⚠️ ₹{deal.value:,.0f} deal — {risk_reason}. "
                    f"Immediate action needed."
                ),
                severity=severity,
                metadata={"deal_id": deal.id, "owner": deal.owner},
            ))

            # A2A Signals: Notify Ops of technical blockers or high-value risks
            if deal.technical_blocker:
                emit_technical_blocker(deal.id, deal.title, deal.value, "Technical blocker preventing closure")
            elif deal.is_high_value:
                emit_deal_at_risk(deal.id, deal.title, deal.value, risk_reason)

            action = self._get_at_risk_deal_action(deal)
            recommendations.append({
                "type": "deal_rescue",
                "target_id": deal.id,
                "target_name": deal.title,
                "priority": severity,
                "owner": deal.owner,
                "action": action,
                "reason": risk_reason,
            })

        # High-value deals with no recent activity
        high_value = sales_store.get_high_value_deals()
        inactive_hv = [d for d in high_value if d.days_in_stage > 5 and d not in stagnant and d not in at_risk]
        for deal in inactive_hv:
            findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="rule_based",
                category="pipeline_risk",
                title=f"💎 High-Value Deal Needs Attention: {deal.title}",
                description=(
                    f"₹{deal.value:,.0f} deal with no activity for {deal.days_in_stage} days. "
                    f"Owner: {deal.owner}."
                ),
                severity="medium",
                data={"deal_id": deal.id, "value": deal.value},
            ))
            recommendations.append({
                "type": "deal_attention",
                "target_id": deal.id,
                "target_name": deal.title,
                "priority": "medium",
                "owner": deal.owner,
                "action": f"Check in on {deal.title} — ₹{deal.value:,.0f} pipeline at stake. "
                          f"Schedule a brief sync with the client this week.",
                "reason": f"High-value deal with {deal.days_in_stage} days of inactivity",
            })

        # Pipeline summary finding
        pipeline = sales_store.get_pipeline_by_stage()
        total_value = sum(s["value"] for s in pipeline.values())
        findings.append(Finding(
            agent_id=self.AGENT_ID,
            type="rule_based",
            category="pipeline_health",
            title="📊 Pipeline Health Summary",
            description=(
                f"Total pipeline: ₹{total_value:,.0f} across {sum(s['count'] for s in pipeline.values())} deals. "
                f"Stages: " + ", ".join(f"{k}: {v['count']} (₹{v['value']:,.0f})" for k, v in pipeline.items())
            ),
            severity="low",
            data={"pipeline": pipeline},
        ))

        sales_logger.info(
            f"Pipeline Risk: {len(stagnant)} stagnant, {len(at_risk)} at-risk, "
            f"{len(inactive_hv)} high-value inactive"
        )
        return findings, alerts, recommendations

    def _get_stagnant_deal_action(self, deal) -> str:
        """Specific recovery action for a stagnant deal."""
        stage_actions = {
            "discovery": (
                f"Re-engage with a fresh angle. Send a personalized email referencing "
                f"new product updates or a relevant case study. "
                f"Suggest a 15-minute 'no-pressure' check-in."
            ),
            "proposal": (
                f"Follow up on the proposal directly. Ask: 'Have you had a chance to review? "
                f"Happy to walk through any section.' If no response in 24h, "
                f"call directly with a revised offer or added incentive."
            ),
            "negotiation": (
                f"Break the deadlock. Offer a time-limited discount or flexible payment terms. "
                f"If pricing is the issue, present a phased rollout option at lower initial cost."
            ),
        }
        return stage_actions.get(
            deal.stage,
            f"Contact {deal.owner} and create an action plan to move {deal.title} forward."
        )

    def _get_at_risk_deal_action(self, deal) -> str:
        """Specific rescue action for an at-risk deal."""
        if deal.technical_blocker:
            return (
                f"URGENT: Escalate '{deal.blocker_description}' to engineering via A2A. "
                f"In parallel, offer the client a workaround demo or partial solution "
                f"to maintain momentum while the full fix is built."
            )
        days_to_close = (deal.expected_close_date - datetime.now()).days
        if days_to_close <= 3:
            return (
                f"CRITICAL: Deal closing in {days_to_close} days. "
                f"Call the decision maker TODAY. Offer an exclusive closing bonus "
                f"(e.g., free onboarding, extended support) to push for signature."
            )
        return (
            f"Deal closing in {days_to_close} days with no recent activity. "
            f"Send a brief, urgent follow-up via WhatsApp: "
            f"'Hi, wanted to touch base before the deadline. Any blockers on your end?'"
        )

    # ═══════════════════════════════════════════════════════════
    #  CAPABILITY 4: AI-Powered Analysis (Gemini)
    # ═══════════════════════════════════════════════════════════

    async def _run_ai_analysis(self) -> list[dict]:
        """Use Gemini to generate deal risk assessment and pipeline narrative."""
        recommendations = []

        try:
            stats = sales_store.get_summary_stats()
            rep_stats = sales_store.get_rep_stats()

            # Build context for Gemini
            stagnant = sales_store.get_stagnant_deals()
            at_risk = sales_store.get_at_risk_deals()

            prompt = f"""You are the AI brain of a Sales Agent in an AI Operations Command Center.
Analyze this sales data and provide actionable intelligence.

PIPELINE STATS:
- Total pipeline value: ₹{stats['pipeline_value']:,.0f}
- Weighted pipeline: ₹{stats['weighted_pipeline']:,.0f}
- Active deals: {stats['active_deals']}
- Won deals: {stats['won_deals']} (₹{stats['won_value']:,.0f})
- Stagnant deals: {stats['stagnant_deals']}
- At-risk deals: {stats['at_risk_deals']}
- Deals with technical blockers: {stats['deals_with_blockers']}

LEAD STATUS:
- Hot leads: {stats['hot_leads']}
- Neglected leads: {stats['neglected_leads']}
- Total active: {stats['active_leads']}

FOLLOW-UP STATUS:
- Overdue: {stats['overdue_followups']}
- Pending: {stats['pending_followups']}

STAGNANT DEALS:
{chr(10).join(f'- {d.title} (₹{d.value:,.0f}, {d.days_in_stage} days inactive, stage: {d.stage}, owner: {d.owner})' for d in stagnant)}

AT-RISK DEALS:
{chr(10).join(f'- {d.title} (₹{d.value:,.0f}, blocker: {d.technical_blocker}, owner: {d.owner})' for d in at_risk)}

REP PERFORMANCE:
{chr(10).join(f'- {name}: {data["active_deals"]} deals, ₹{data["pipeline_value"]:,.0f} value, {data["overdue_followups"]} overdue follow-ups' for name, data in rep_stats.items())}

Respond in this EXACT JSON format (no markdown, no code fences):
{{
    "pipeline_narrative": "2-3 sentence executive summary of pipeline health",
    "deal_risk_assessment": "2-3 sentence assessment of deal risks and what needs immediate attention",
    "rep_actions": [
        {{"rep": "Rep Name", "action": "Specific action recommendation", "priority": "high/medium/low"}}
    ],
    "top_priority": "Single most important action to take RIGHT NOW"
}}"""

            response = self._gemini_client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )

            import json
            text = response.text.strip()
            # Clean potential markdown fences
            if text.startswith("```"):
                text = text.split("\n", 1)[1]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()

            ai_result = json.loads(text)

            # Convert AI insights to recommendations
            recommendations.append({
                "type": "ai_pipeline_narrative",
                "priority": "high",
                "action": ai_result.get("pipeline_narrative", ""),
                "reason": "AI-generated executive pipeline summary",
            })

            recommendations.append({
                "type": "ai_risk_assessment",
                "priority": "high",
                "action": ai_result.get("deal_risk_assessment", ""),
                "reason": "AI-generated deal risk assessment",
            })

            recommendations.append({
                "type": "ai_top_priority",
                "priority": "critical",
                "action": ai_result.get("top_priority", ""),
                "reason": "AI-identified #1 priority action",
            })

            for rep_action in ai_result.get("rep_actions", []):
                recommendations.append({
                    "type": "ai_rep_action",
                    "owner": rep_action.get("rep", ""),
                    "priority": rep_action.get("priority", "medium"),
                    "action": rep_action.get("action", ""),
                    "reason": "AI-generated per-rep recommendation",
                })

            sales_logger.info("AI analysis completed successfully")

        except Exception as e:
            sales_logger.warning(f"AI analysis failed: {e}. Skipping.")

        return recommendations

    # ═══════════════════════════════════════════════════════════
    #  ESCALATION & A2A SIGNALS
    # ═══════════════════════════════════════════════════════════

    def _process_escalations(self, findings: list[Finding], alerts: list[Alert]):
        """Create escalations for critical items needing human attention."""
        for alert in alerts:
            if alert.severity in ("critical", "high"):
                esc = Escalation(
                    agent_id=self.AGENT_ID,
                    title=alert.title,
                    context=alert.description,
                    severity=alert.severity,
                    status="pending",
                )
                # Avoid duplicate escalations
                existing_titles = {e.title for e in self.escalations if e.status == "pending"}
                if esc.title not in existing_titles:
                    self.escalations.append(esc)
                    sales_logger.info(f"📢 Escalation: {esc.title}")

    def _emit_signals(self):
        """Emit A2A signals to other agents. Agents communicate via signals only."""

        # Technical blocker → ask Ops to fix
        blockers = sales_store.get_deals_with_blockers()
        for deal in blockers:
            emit_technical_blocker(
                deal_id=deal.id,
                title=deal.title,
                value=deal.value,
                description=deal.blocker_description or "Technical issue blocking deal",
            )

        # High-value at-risk deals → inform Ops
        at_risk_hv = [d for d in sales_store.get_at_risk_deals() if d.is_high_value]
        for deal in at_risk_hv:
            emit_deal_at_risk(
                deal_id=deal.id,
                title=deal.title,
                value=deal.value,
                reason="High-value deal at risk — closing soon with blockers or inactivity",
            )

        # Deals that need feature prioritization
        for deal in blockers:
            if deal.is_high_value:
                emit_prioritize_feature(
                    deal_id=deal.id,
                    title=deal.title,
                    value=deal.value,
                    feature=deal.blocker_description or "Feature needed by client",
                )

        # Closed deals → Ops should create delivery tasks
        closed = sales_store.get_recently_closed()
        for deal in closed:
            emit_deal_closed(
                deal_id=deal.id,
                title=deal.title,
                value=deal.value,
                owner=deal.owner,
            )

    # ─── Status & Getters ──────────────────────────────────────

    def get_status(self) -> dict:
        """Get the current agent status."""
        stats = sales_store.get_summary_stats()
        return {
            "agent_id": self.AGENT_ID,
            "name": self.NAME,
            "role": self.ROLE,
            "status": self.status,
            "last_scan": self.last_scan.isoformat() if self.last_scan else None,
            "scan_count": self.scan_count,
            "findings_count": len(self.findings),
            "alerts_count": len(self.alerts),
            "escalations_count": len([e for e in self.escalations if e.status == "pending"]),
            "recommendations_count": len(self.recommendations),
            "metrics": stats,
        }

    def get_findings(self, limit: int = 50) -> list[dict]:
        """Get recent findings."""
        return [f.model_dump() for f in self.findings[-limit:]]

    def get_alerts(self, limit: int = 30) -> list[dict]:
        """Get recent alerts."""
        return [a.model_dump() for a in self.alerts[-limit:]]

    def get_escalations(self) -> list[dict]:
        """Get all escalations."""
        return [e.model_dump() for e in self.escalations]

    def get_recommendations(self) -> list[dict]:
        """Get latest recommendations."""
        return self.recommendations

    def get_metrics(self) -> dict:
        """Get sales dashboard metrics."""
        stats = sales_store.get_summary_stats()
        rep_stats = sales_store.get_rep_stats()
        pipeline = sales_store.get_pipeline_by_stage()
        return {
            "summary": stats,
            "rep_performance": rep_stats,
            "pipeline_stages": pipeline,
        }

    def get_leads(self) -> list[dict]:
        """Get all leads with computed properties."""
        return [l.to_dict() for l in sales_store.leads]

    def get_hot_leads(self) -> list[dict]:
        """Get hot leads only."""
        return [l.to_dict() for l in sales_store.get_hot_leads()]

    def get_deals(self) -> list[dict]:
        """Get all deals with computed properties."""
        return [d.to_dict() for d in sales_store.deals]

    def get_at_risk_deals(self) -> list[dict]:
        """Get at-risk and stagnant deals."""
        at_risk = sales_store.get_at_risk_deals()
        stagnant = sales_store.get_stagnant_deals()
        combined = list({d.id: d for d in at_risk + stagnant}.values())
        return [d.to_dict() for d in combined]

    def get_overdue_followups(self) -> list[dict]:
        """Get overdue follow-ups with suggestions."""
        return [f.to_dict() for f in sales_store.get_overdue_followups()]

    # ─── Escalation Actions ────────────────────────────────────

    def resolve_escalation(self, escalation_id: str, notes: str = "") -> bool:
        """Resolve an escalation."""
        for esc in self.escalations:
            if esc.id == escalation_id:
                esc.status = "resolved"
                esc.resolved_at = datetime.now()
                sales_logger.info(f"Escalation resolved: {esc.title}")
                return True
        return False

    def dismiss_escalation(self, escalation_id: str) -> bool:
        """Dismiss an escalation."""
        for esc in self.escalations:
            if esc.id == escalation_id:
                esc.status = "dismissed"
                esc.resolved_at = datetime.now()
                sales_logger.info(f"Escalation dismissed: {esc.title}")
                return True
        return False

    # ─── A2A Message Handler ───────────────────────────────────

    def handle_a2a_message(self, message):
        """Handle incoming A2A messages from Ops or other agents."""
        sales_logger.info(
            f"Received A2A from '{message.from_agent}': {message.content[:80]}"
        )

        event = message.metadata.get("event", "")

        if event == "blocker_resolved":
            deal_id = message.metadata.get("deal_id", "")
            sales_logger.info(f"✅ Blocker resolved for deal {deal_id}")
            self.findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="a2a_update",
                category="blocker_update",
                title=f"✅ Blocker Resolved: {deal_id}",
                description=message.content,
                severity="low",
                data=message.metadata,
            ))

        elif event == "feature_prioritized":
            deal_id = message.metadata.get("deal_id", "")
            eta = message.metadata.get("eta", "unknown")
            sales_logger.info(f"📋 Feature prioritized for deal {deal_id}, ETA: {eta}")
            self.findings.append(Finding(
                agent_id=self.AGENT_ID,
                type="a2a_update",
                category="feature_update",
                title=f"📋 Feature Prioritized: {deal_id}",
                description=f"ETA: {eta}. {message.content}",
                severity="low",
                data=message.metadata,
            ))

        elif event == "task_completed":
            sales_logger.info(f"Ops completed a task: {message.content[:50]}")

        message.acknowledged = True


# Singleton
sales_agent = SalesAgent()
