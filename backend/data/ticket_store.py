"""Mock data for Support Agent — simulates real-world support scenarios."""

from datetime import datetime, timedelta
from typing import Optional
from ..schemas.ticket import Ticket

class TicketStore:
    """Mock database for support tickets."""

    def __init__(self):
        self._tickets: list[Ticket] = []
        self._initialized = False

    def initialize(self):
        """Seed the store with mock tickets."""
        if self._initialized:
            return

        now = datetime.now()

        # Mock Tickets
        self._tickets = [
            # 1. SLA BREACHED: High priority, open too long
            Ticket(
                id="tick-001",
                customer_id="cust-101",
                ticket_status="open",
                issue_type="technical",
                severity="high",
                customer_tier="premium",
                created_at=now - timedelta(days=2),
                last_updated=now - timedelta(days=1),
                sla_deadline=now - timedelta(hours=12), # Breached 12h ago
                assigned_owner="Anil Kumar"
            ),
            # 2. SLA AT RISK: VIP customer, approaching deadline
            Ticket(
                id="tick-002",
                customer_id="cust-202",
                ticket_status="pending",
                issue_type="billing",
                severity="medium",
                customer_tier="VIP",
                created_at=now - timedelta(hours=20),
                last_updated=now - timedelta(hours=2),
                sla_deadline=now + timedelta(hours=2), # Deadline in 2h
                assigned_owner="Sita Ram"
            ),
            # 3. STAGNANT: Normal tier, no activity for 3 days
            Ticket(
                id="tick-003",
                customer_id="cust-303",
                ticket_status="open",
                issue_type="feature_request",
                severity="low",
                customer_tier="normal",
                created_at=now - timedelta(days=5),
                last_updated=now - timedelta(days=3),
                sla_deadline=now + timedelta(days=2),
                assigned_owner=None
            ),
            # 4. CHURN RISK: Refund request, VIP customer, frustrated activity
            Ticket(
                id="tick-004",
                customer_id="cust-404",
                ticket_status="open",
                issue_type="refund",
                severity="critical",
                customer_tier="VIP",
                created_at=now - timedelta(hours=6),
                last_updated=now - timedelta(minutes=30),
                sla_deadline=now + timedelta(hours=18),
                assigned_owner="Manager Rajesh"
            ),
            # 5. BOTTLENECK SIGNAL: Repeated technical issue (Delivery Delay)
            Ticket(
                id="tick-005",
                customer_id="cust-505",
                ticket_status="open",
                issue_type="technical",
                severity="medium",
                customer_tier="normal",
                created_at=now - timedelta(hours=4),
                last_updated=now - timedelta(hours=1),
                sla_deadline=now + timedelta(hours=20),
                assigned_owner="Anil Kumar"
            ),
            Ticket(
                id="tick-006",
                customer_id="cust-606",
                ticket_status="open",
                issue_type="technical",
                severity="medium",
                customer_tier="normal",
                created_at=now - timedelta(hours=3),
                last_updated=now - timedelta(hours=1),
                sla_deadline=now + timedelta(hours=21),
                assigned_owner="Anil Kumar"
            ),
            # 6. HEALTHY: Resolved ticket
            Ticket(
                id="tick-007",
                customer_id="cust-707",
                ticket_status="resolved",
                issue_type="billing",
                severity="low",
                customer_tier="normal",
                created_at=now - timedelta(days=1),
                last_updated=now - timedelta(hours=5),
                sla_deadline=now + timedelta(days=1),
                assigned_owner="Sita Ram"
            ),
        ]
        self._initialized = True

    def get_all_tickets(self) -> list[Ticket]:
        return self._tickets

    def get_unresolved_tickets(self) -> list[Ticket]:
        return [t for t in self._tickets if t.ticket_status not in ("resolved", "closed")]

    def get_sla_breaches(self) -> list[Ticket]:
        return [t for t in self.get_unresolved_tickets() if t.is_sla_breached]

    def get_sla_at_risk(self) -> list[Ticket]:
        return [t for t in self.get_unresolved_tickets() if t.is_sla_at_risk]

    def get_stagnant_tickets(self) -> list[Ticket]:
        return [t for t in self.get_unresolved_tickets() if t.is_stagnant]

    def get_summary_stats(self) -> dict:
        unresolved = self.get_unresolved_tickets()
        return {
            "total_tickets": len(self._tickets),
            "unresolved": len(unresolved),
            "open_tickets": len(unresolved),
            "sla_breached": len(self.get_sla_breaches()),
            "sla_at_risk": len(self.get_sla_at_risk()),
            "stagnant": len(self.get_stagnant_tickets()),
            "vip_count": len([t for t in unresolved if t.customer_tier == "VIP"]),
        }

# Singleton
ticket_store = TicketStore()
