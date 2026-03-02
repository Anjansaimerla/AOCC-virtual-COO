"""Sales Store — Deterministic, presentation-ready B2B mock data.

All data is hardcoded so the demo looks identical every server boot.
Agents query the store — they never touch data directly.
"""

from datetime import datetime, timedelta
from ..schemas.sales import Lead, Deal, FollowUp

# ─── Deterministic Time Anchors ─────────────────────────────────

now = datetime.now()

# ─── Sales Reps ─────────────────────────────────────────────────

SALES_REPS = ["Priya Kapoor", "Arjun Mehta", "Kavita Singh", "Vikram Desai"]


# ─── Hardcoded Leads ────────────────────────────────────────────

def generate_leads() -> list[Lead]:
    """15 deterministic B2B leads designed to trigger specific agent alerts."""
    return [
        # ── HOT LEADS (Score 85+) ──────────────────────────────
        Lead(
            id="lead-001",
            company_name="TechVista Solutions",
            contact_name="Rajesh Menon",
            contact_role="CTO",
            industry="SaaS",
            status="qualified",
            score=92,
            source="referral",
            created_at=now - timedelta(days=8),
            last_contacted=now - timedelta(days=1),
            notes="Interested in enterprise plan. Requested ROI analysis."
        ),
        Lead(
            id="lead-002",
            company_name="CloudNine Infrastructure",
            contact_name="Anita Sharma",
            contact_role="VP Engineering",
            industry="Cloud Services",
            status="qualified",
            score=88,
            source="event",
            created_at=now - timedelta(days=15),
            last_contacted=now - timedelta(days=2),
            notes="Met at SaaS Conf 2026. Evaluating 3 vendors."
        ),
        Lead(
            id="lead-003",
            company_name="PayBridge Fintech",
            contact_name="Suresh Iyer",
            contact_role="Head of Product",
            industry="Fintech",
            status="contacted",
            score=90,
            source="outbound",
            created_at=now - timedelta(days=5),
            last_contacted=now - timedelta(hours=18),
            notes="Compliance-heavy. Needs SOC2 proof before demo."
        ),

        # ── WARM LEADS (Score 50-84) ───────────────────────────
        Lead(
            id="lead-004",
            company_name="GreenLeaf AgriTech",
            contact_name="Meena Patel",
            contact_role="CEO",
            industry="AgriTech",
            status="contacted",
            score=72,
            source="website",
            created_at=now - timedelta(days=20),
            last_contacted=now - timedelta(days=4),
            notes="Small team. Budget-conscious but high intent."
        ),
        Lead(
            id="lead-005",
            company_name="UrbanLogix Delivery",
            contact_name="Amit Saxena",
            contact_role="Operations Head",
            industry="Logistics",
            status="contacted",
            score=65,
            source="organic",
            created_at=now - timedelta(days=12),
            last_contacted=now - timedelta(days=10),  # NEGLECTED — 10 days!
            notes="Needs fleet tracking integration."
        ),
        Lead(
            id="lead-006",
            company_name="MediSync Health",
            contact_name="Dr. Priya Rao",
            contact_role="Chief Digital Officer",
            industry="HealthTech",
            status="new",
            score=78,
            source="referral",
            created_at=now - timedelta(days=3),
            last_contacted=None,  # Never contacted — 3 days old
            notes="Referred by CloudNine CTO. HIPAA compliance needed."
        ),
        Lead(
            id="lead-007",
            company_name="EduSpark Learning",
            contact_name="Kavya Nair",
            contact_role="Founder",
            industry="EdTech",
            status="contacted",
            score=58,
            source="event",
            created_at=now - timedelta(days=25),
            last_contacted=now - timedelta(days=14),  # NEGLECTED — 14 days!
            notes="Small startup. Wants freemium first."
        ),
        Lead(
            id="lead-008",
            company_name="Nexus Retail Corp",
            contact_name="Rohan Kulkarni",
            contact_role="CIO",
            industry="Retail",
            status="contacted",
            score=70,
            source="outbound",
            created_at=now - timedelta(days=18),
            last_contacted=now - timedelta(days=6),
            notes="200+ stores. Looking for POS analytics."
        ),

        # ── COLD LEADS (Score <50) ─────────────────────────────
        Lead(
            id="lead-009",
            company_name="SteelForge Industries",
            contact_name="Vikrant Choudhary",
            contact_role="Plant Manager",
            industry="Manufacturing",
            status="contacted",
            score=35,
            source="outbound",
            created_at=now - timedelta(days=40),
            last_contacted=now - timedelta(days=20),  # NEGLECTED — 20 days!
            notes="Not tech-savvy. Needs hand-holding."
        ),
        Lead(
            id="lead-010",
            company_name="PureWater Solutions",
            contact_name="Sanjay Malhotra",
            contact_role="MD",
            industry="Utilities",
            status="new",
            score=28,
            source="website",
            created_at=now - timedelta(days=30),
            last_contacted=None,  # NEGLECTED — never contacted, 30 days!
            notes="Filled form but didn't respond to email."
        ),
        Lead(
            id="lead-011",
            company_name="QuickBite Foods",
            contact_name="Neha Gupta",
            contact_role="Marketing Head",
            industry="F&B",
            status="contacted",
            score=42,
            source="organic",
            created_at=now - timedelta(days=35),
            last_contacted=now - timedelta(days=15),
            notes="Interested but no final decision maker access."
        ),

        # ── QUALIFIED / UNQUALIFIED ────────────────────────────
        Lead(
            id="lead-012",
            company_name="AeroSpace Dynamics",
            contact_name="Col. Rajan Singh",
            contact_role="Procurement Head",
            industry="Defense",
            status="qualified",
            score=82,
            source="referral",
            created_at=now - timedelta(days=22),
            last_contacted=now - timedelta(days=3),
            notes="Government procurement cycle — 6-month timeline."
        ),
        Lead(
            id="lead-013",
            company_name="Zephyr Analytics",
            contact_name="Deepika Joshi",
            contact_role="Data Science Lead",
            industry="Analytics",
            status="qualified",
            score=75,
            source="website",
            created_at=now - timedelta(days=10),
            last_contacted=now - timedelta(days=1),
            notes="Wants ML pipeline integration. Technical buyer."
        ),
        Lead(
            id="lead-014",
            company_name="OceanFreight Logistics",
            contact_name="Ramesh Pillai",
            contact_role="COO",
            industry="Shipping",
            status="unqualified",
            score=20,
            source="outbound",
            created_at=now - timedelta(days=45),
            last_contacted=now - timedelta(days=30),
            notes="Budget too small. No tech team."
        ),
        Lead(
            id="lead-015",
            company_name="BrightStar Energy",
            contact_name="Arun Krishnan",
            contact_role="VP Operations",
            industry="Renewable Energy",
            status="new",
            score=68,
            source="event",
            created_at=now - timedelta(days=2),
            last_contacted=None,
            notes="Met at CleanTech Summit. Strong interest in IoT dashboards."
        ),
    ]


# ─── Hardcoded Deals ────────────────────────────────────────────

def generate_deals() -> list[Deal]:
    """12 deterministic deals across all pipeline stages."""
    return [
        # ── STAGNANT DEALS (No activity > 14 days) ─────────────
        Deal(
            id="deal-001",
            lead_id="lead-005",
            title="UrbanLogix — Fleet Tracking Suite",
            owner="Arjun Mehta",
            value=350000,  # ₹3.5L
            stage="proposal",
            probability=40,
            created_at=now - timedelta(days=45),
            expected_close_date=now + timedelta(days=15),
            last_activity=now - timedelta(days=18),  # STAGNANT — 18 days!
            notes="Proposal sent but no response. Contact went silent."
        ),
        Deal(
            id="deal-002",
            lead_id="lead-011",
            title="QuickBite — POS Analytics Platform",
            owner="Kavita Singh",
            value=480000,  # ₹4.8L
            stage="discovery",
            probability=20,
            created_at=now - timedelta(days=30),
            expected_close_date=now + timedelta(days=45),
            last_activity=now - timedelta(days=22),  # STAGNANT — 22 days!
            notes="Marketing head interested but no budget approval yet."
        ),

        # ── AT-RISK DEALS (Closing soon + issues) ──────────────
        Deal(
            id="deal-003",
            lead_id="lead-001",
            title="TechVista — Enterprise License (Annual)",
            owner="Priya Kapoor",
            value=720000,  # ₹7.2L — HIGH VALUE
            stage="negotiation",
            probability=65,
            created_at=now - timedelta(days=35),
            expected_close_date=now + timedelta(days=5),  # Closing in 5 days!
            last_activity=now - timedelta(days=4),  # No activity for 4 days
            notes="Price negotiation stuck. Competitor offering 15% less."
        ),
        Deal(
            id="deal-004",
            lead_id="lead-002",
            title="CloudNine — Infrastructure Monitoring",
            owner="Vikram Desai",
            value=550000,  # ₹5.5L — HIGH VALUE
            stage="proposal",
            probability=50,
            created_at=now - timedelta(days=28),
            expected_close_date=now + timedelta(days=6),  # Closing in 6 days!
            last_activity=now - timedelta(days=5),
            technical_blocker=True,  # TECHNICAL BLOCKER → A2A to Ops!
            blocker_description="Client needs Kubernetes monitoring support — our backend doesn't have it yet.",
            notes="VP Engineering wants K8s dashboards before sign-off."
        ),

        # ── HEALTHY DEALS (Active, progressing) ────────────────
        Deal(
            id="deal-005",
            lead_id="lead-003",
            title="PayBridge — Compliance Dashboard",
            owner="Priya Kapoor",
            value=900000,  # ₹9L — HIGHEST VALUE
            stage="discovery",
            probability=30,
            created_at=now - timedelta(days=10),
            expected_close_date=now + timedelta(days=60),
            last_activity=now - timedelta(hours=6),
            notes="SOC2 audit docs shared. Next: technical demo with security team."
        ),
        Deal(
            id="deal-006",
            lead_id="lead-004",
            title="GreenLeaf — Farm Analytics MVP",
            owner="Arjun Mehta",
            value=150000,  # ₹1.5L
            stage="proposal",
            probability=55,
            created_at=now - timedelta(days=20),
            expected_close_date=now + timedelta(days=30),
            last_activity=now - timedelta(days=2),
            notes="Proposal accepted in principle. Awaiting board approval."
        ),
        Deal(
            id="deal-007",
            lead_id="lead-012",
            title="AeroSpace Dynamics — Procurement Tracker",
            owner="Vikram Desai",
            value=1200000,  # ₹12L — MEGA DEAL
            stage="discovery",
            probability=15,
            created_at=now - timedelta(days=15),
            expected_close_date=now + timedelta(days=180),
            last_activity=now - timedelta(days=1),
            notes="Long sales cycle. Government RFP expected in 3 months."
        ),
        Deal(
            id="deal-008",
            lead_id="lead-013",
            title="Zephyr — ML Pipeline Integration",
            owner="Kavita Singh",
            value=320000,  # ₹3.2L
            stage="negotiation",
            probability=70,
            created_at=now - timedelta(days=22),
            expected_close_date=now + timedelta(days=12),
            last_activity=now - timedelta(hours=8),
            notes="Final pricing discussion. High probability close."
        ),

        # ── TECHNICAL BLOCKER DEAL ─────────────────────────────
        Deal(
            id="deal-009",
            lead_id="lead-008",
            title="Nexus Retail — POS Analytics (200 stores)",
            owner="Arjun Mehta",
            value=680000,  # ₹6.8L — HIGH VALUE
            stage="proposal",
            probability=45,
            created_at=now - timedelta(days=25),
            expected_close_date=now + timedelta(days=20),
            last_activity=now - timedelta(days=7),
            technical_blocker=True,
            blocker_description="Need real-time POS data ingestion API — engineering hasn't built it yet.",
            notes="CIO wants live demo with real POS data before proceeding."
        ),

        # ── CLOSED WON (For A2A deal_closed signal) ────────────
        Deal(
            id="deal-010",
            lead_id="lead-006",
            title="MediSync — Patient Dashboard v1",
            owner="Priya Kapoor",
            value=280000,  # ₹2.8L
            stage="closed_won",
            probability=100,
            created_at=now - timedelta(days=60),
            expected_close_date=now - timedelta(days=3),
            last_activity=now - timedelta(days=1),
            notes="Contract signed. Delivery to start next week."
        ),
        Deal(
            id="deal-011",
            lead_id="lead-015",
            title="BrightStar — IoT Dashboard Pilot",
            owner="Kavita Singh",
            value=180000,  # ₹1.8L
            stage="closed_won",
            probability=100,
            created_at=now - timedelta(days=40),
            expected_close_date=now - timedelta(days=1),
            last_activity=now - timedelta(hours=12),
            notes="Pilot project signed. 3-month trial."
        ),

        # ── CLOSED LOST ────────────────────────────────────────
        Deal(
            id="deal-012",
            lead_id="lead-014",
            title="OceanFreight — Shipping Tracker",
            owner="Vikram Desai",
            value=95000,
            stage="closed_lost",
            probability=0,
            created_at=now - timedelta(days=50),
            expected_close_date=now - timedelta(days=10),
            last_activity=now - timedelta(days=10),
            notes="Lost to competitor. Budget constraints."
        ),
    ]


# ─── Hardcoded Follow-ups ───────────────────────────────────────

def generate_followups() -> list[FollowUp]:
    """20 deterministic follow-ups, 6+ designed to be overdue."""
    return [
        # ── OVERDUE FOLLOW-UPS (Critical Alerts) ───────────────
        FollowUp(
            id="fu-001",
            target_id="lead-005",
            target_type="lead",
            target_name="UrbanLogix Delivery",
            owner="Arjun Mehta",
            action="call",
            due_date=now - timedelta(days=5),  # 5 DAYS OVERDUE
            status="pending",
            suggested_message="Call Amit Saxena to re-engage. Mention new fleet API feature.",
            notes="Lead going cold — urgent follow-up needed."
        ),
        FollowUp(
            id="fu-002",
            target_id="deal-001",
            target_type="deal",
            target_name="UrbanLogix — Fleet Tracking Suite",
            owner="Arjun Mehta",
            action="email",
            due_date=now - timedelta(days=4),  # 4 DAYS OVERDUE
            status="pending",
            suggested_message="Follow up on proposal with ROI breakdown + case study from logistics client.",
            notes="Deal stagnant since proposal. No response."
        ),
        FollowUp(
            id="fu-003",
            target_id="deal-003",
            target_type="deal",
            target_name="TechVista — Enterprise License",
            owner="Priya Kapoor",
            action="call",
            due_date=now - timedelta(days=2),  # 2 DAYS OVERDUE
            status="pending",
            suggested_message="Negotiate pricing. Offer Q1 discount or extended trial to counter competitor.",
            notes="High-value deal at risk — competitor undercutting by 15%."
        ),
        FollowUp(
            id="fu-004",
            target_id="lead-007",
            target_type="lead",
            target_name="EduSpark Learning",
            owner="Kavita Singh",
            action="whatsapp",
            due_date=now - timedelta(days=7),  # 7 DAYS OVERDUE
            status="pending",
            suggested_message="Quick WhatsApp: 'Hi Kavya, just launched our freemium tier — perfect for startups like EduSpark! 🎉 Want a walkthrough?'",
            notes="Lead mentioned freemium. Use as hook."
        ),
        FollowUp(
            id="fu-005",
            target_id="lead-009",
            target_type="lead",
            target_name="SteelForge Industries",
            owner="Vikram Desai",
            action="call",
            due_date=now - timedelta(days=10),  # 10 DAYS OVERDUE
            status="pending",
            suggested_message="Call Vikrant. Offer free on-site consultation to build trust.",
            notes="Cold lead but high lifetime value potential."
        ),
        FollowUp(
            id="fu-006",
            target_id="deal-004",
            target_type="deal",
            target_name="CloudNine — Infrastructure Monitoring",
            owner="Vikram Desai",
            action="demo",
            due_date=now - timedelta(days=1),  # 1 DAY OVERDUE
            status="pending",
            suggested_message="Schedule K8s monitoring demo ASAP. Involve engineering team.",
            notes="Technical blocker — VP wants Kubernetes dashboards."
        ),

        # ── UPCOMING / ON-TIME FOLLOW-UPS ──────────────────────
        FollowUp(
            id="fu-007",
            target_id="deal-005",
            target_type="deal",
            target_name="PayBridge — Compliance Dashboard",
            owner="Priya Kapoor",
            action="demo",
            due_date=now + timedelta(days=2),
            status="pending",
            suggested_message="Technical demo with PayBridge security team. Prepare SOC2 compliance walkthrough.",
        ),
        FollowUp(
            id="fu-008",
            target_id="lead-006",
            target_type="lead",
            target_name="MediSync Health",
            owner="Priya Kapoor",
            action="email",
            due_date=now + timedelta(days=1),
            status="pending",
            suggested_message="Send intro email with HIPAA compliance case study. Mention referral from CloudNine.",
        ),
        FollowUp(
            id="fu-009",
            target_id="deal-006",
            target_type="deal",
            target_name="GreenLeaf — Farm Analytics MVP",
            owner="Arjun Mehta",
            action="call",
            due_date=now + timedelta(days=3),
            status="pending",
            suggested_message="Check in on board approval status. Offer pilot pricing if needed.",
        ),
        FollowUp(
            id="fu-010",
            target_id="deal-008",
            target_type="deal",
            target_name="Zephyr — ML Pipeline Integration",
            owner="Kavita Singh",
            action="proposal",
            due_date=now + timedelta(days=1),
            status="pending",
            suggested_message="Send final pricing proposal with volume discount tiers.",
        ),
        FollowUp(
            id="fu-011",
            target_id="lead-015",
            target_type="lead",
            target_name="BrightStar Energy",
            owner="Kavita Singh",
            action="whatsapp",
            due_date=now + timedelta(days=1),
            status="pending",
            suggested_message="Follow up from CleanTech Summit. Share IoT dashboard demo link.",
        ),
        FollowUp(
            id="fu-012",
            target_id="deal-009",
            target_type="deal",
            target_name="Nexus Retail — POS Analytics",
            owner="Arjun Mehta",
            action="email",
            due_date=now + timedelta(days=4),
            status="pending",
            suggested_message="Update CIO on POS API development timeline from engineering.",
        ),
        FollowUp(
            id="fu-013",
            target_id="lead-008",
            target_type="lead",
            target_name="Nexus Retail Corp",
            owner="Arjun Mehta",
            action="call",
            due_date=now + timedelta(days=5),
            status="pending",
            suggested_message="Align with CIO on demo scope for 200-store rollout.",
        ),
        FollowUp(
            id="fu-014",
            target_id="deal-007",
            target_type="deal",
            target_name="AeroSpace — Procurement Tracker",
            owner="Vikram Desai",
            action="email",
            due_date=now + timedelta(days=7),
            status="pending",
            suggested_message="Share government compliance docs + security clearance process.",
        ),

        # ── COMPLETED FOLLOW-UPS ───────────────────────────────
        FollowUp(
            id="fu-015",
            target_id="deal-010",
            target_type="deal",
            target_name="MediSync — Patient Dashboard v1",
            owner="Priya Kapoor",
            action="proposal",
            due_date=now - timedelta(days=5),
            status="completed",
            notes="Sent final contract. Deal closed won."
        ),
        FollowUp(
            id="fu-016",
            target_id="lead-001",
            target_type="lead",
            target_name="TechVista Solutions",
            owner="Priya Kapoor",
            action="demo",
            due_date=now - timedelta(days=8),
            status="completed",
            notes="Demo went great. Moved to negotiation."
        ),
        FollowUp(
            id="fu-017",
            target_id="deal-011",
            target_type="deal",
            target_name="BrightStar — IoT Dashboard Pilot",
            owner="Kavita Singh",
            action="call",
            due_date=now - timedelta(days=3),
            status="completed",
            notes="Pilot terms agreed. Contract signed."
        ),
        FollowUp(
            id="fu-018",
            target_id="lead-002",
            target_type="lead",
            target_name="CloudNine Infrastructure",
            owner="Vikram Desai",
            action="email",
            due_date=now - timedelta(days=4),
            status="completed",
            notes="Shared product comparison sheet."
        ),
        FollowUp(
            id="fu-019",
            target_id="lead-013",
            target_type="lead",
            target_name="Zephyr Analytics",
            owner="Kavita Singh",
            action="demo",
            due_date=now - timedelta(days=2),
            status="completed",
            notes="ML pipeline demo. Client impressed."
        ),

        # ── CANCELLED ──────────────────────────────────────────
        FollowUp(
            id="fu-020",
            target_id="lead-014",
            target_type="lead",
            target_name="OceanFreight Logistics",
            owner="Vikram Desai",
            action="call",
            due_date=now - timedelta(days=12),
            status="cancelled",
            notes="Lead disqualified. Not a fit."
        ),
    ]


# ─── Data Store Class ───────────────────────────────────────────

class SalesStore:
    """
    Manages sales data state.
    Agents access data ONLY through this store's query methods.
    """

    def __init__(self):
        self.leads: list[Lead] = []
        self.deals: list[Deal] = []
        self.followups: list[FollowUp] = []
        self._initialize()

    def _initialize(self):
        """Populate with deterministic mock data."""
        self.leads = generate_leads()
        self.deals = generate_deals()
        self.followups = generate_followups()

    # ─── Lead Queries ──────────────────────────────────────────

    def get_hot_leads(self) -> list[Lead]:
        """Score >= 85, not unqualified."""
        return [l for l in self.leads if l.priority_tier == "hot" and l.status != "unqualified"]

    def get_warm_leads(self) -> list[Lead]:
        return [l for l in self.leads if l.priority_tier == "warm" and l.status != "unqualified"]

    def get_cold_leads(self) -> list[Lead]:
        return [l for l in self.leads if l.priority_tier == "cold"]

    def get_neglected_leads(self) -> list[Lead]:
        return [l for l in self.leads if l.is_neglected]

    def get_active_leads(self) -> list[Lead]:
        return [l for l in self.leads if l.status != "unqualified"]

    # ─── Deal Queries ──────────────────────────────────────────

    def get_active_deals(self) -> list[Deal]:
        return [d for d in self.deals if d.stage not in ("closed_won", "closed_lost")]

    def get_stagnant_deals(self) -> list[Deal]:
        return [d for d in self.deals if d.is_stagnant]

    def get_at_risk_deals(self) -> list[Deal]:
        return [d for d in self.deals if d.is_at_risk]

    def get_deals_with_blockers(self) -> list[Deal]:
        return [d for d in self.deals if d.technical_blocker and d.stage not in ("closed_won", "closed_lost")]

    def get_high_value_deals(self) -> list[Deal]:
        return [d for d in self.deals if d.is_high_value and d.stage not in ("closed_won", "closed_lost")]

    def get_recently_closed(self) -> list[Deal]:
        return [d for d in self.deals if d.stage == "closed_won"]

    def get_pipeline_by_stage(self) -> dict:
        """Group active deals by stage with value totals."""
        stages = {}
        for d in self.get_active_deals():
            if d.stage not in stages:
                stages[d.stage] = {"count": 0, "value": 0, "deals": []}
            stages[d.stage]["count"] += 1
            stages[d.stage]["value"] += d.value
            stages[d.stage]["deals"].append(d.id)
        return stages

    # ─── Follow-up Queries ─────────────────────────────────────

    def get_overdue_followups(self) -> list[FollowUp]:
        return [f for f in self.followups if f.is_overdue]

    def get_pending_followups(self) -> list[FollowUp]:
        return [f for f in self.followups if f.status == "pending"]

    # ─── Aggregated Stats ──────────────────────────────────────

    def get_summary_stats(self) -> dict:
        """High-level sales metrics."""
        active_deals = self.get_active_deals()
        pipeline_value = sum(d.value for d in active_deals)
        weighted_pipeline = sum(d.weighted_value for d in active_deals)
        won_deals = self.get_recently_closed()
        won_value = sum(d.value for d in won_deals)

        return {
            "total_leads": len(self.leads),
            "active_leads": len(self.get_active_leads()),
            "hot_leads": len(self.get_hot_leads()),
            "neglected_leads": len(self.get_neglected_leads()),
            "active_deals": len(active_deals),
            "pipeline_value": pipeline_value,
            "weighted_pipeline": weighted_pipeline,
            "won_deals": len(won_deals),
            "won_value": won_value,
            "stagnant_deals": len(self.get_stagnant_deals()),
            "at_risk_deals": len(self.get_at_risk_deals()),
            "deals_with_blockers": len(self.get_deals_with_blockers()),
            "overdue_followups": len(self.get_overdue_followups()),
            "pending_followups": len(self.get_pending_followups()),
        }

    def get_rep_stats(self) -> dict:
        """Per-rep performance metrics."""
        reps = {}
        for rep in SALES_REPS:
            rep_deals = [d for d in self.deals if d.owner == rep]
            rep_active = [d for d in rep_deals if d.stage not in ("closed_won", "closed_lost")]
            rep_won = [d for d in rep_deals if d.stage == "closed_won"]
            rep_followups = [f for f in self.followups if f.owner == rep]
            rep_overdue = [f for f in rep_followups if f.is_overdue]

            reps[rep] = {
                "active_deals": len(rep_active),
                "pipeline_value": sum(d.value for d in rep_active),
                "won_deals": len(rep_won),
                "won_value": sum(d.value for d in rep_won),
                "pending_followups": len([f for f in rep_followups if f.status == "pending"]),
                "overdue_followups": len(rep_overdue),
            }
        return reps


# Singleton
sales_store = SalesStore()
