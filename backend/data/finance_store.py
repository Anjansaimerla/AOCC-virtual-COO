"""
Mock Finance Data Store
Simulates invoices, cloud infrastructure usage, and SaaS subscriptions.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime, timedelta

# ─── MODELS ──────────────────────────────────────────────────────────

class Invoice(BaseModel):
    id: str
    client_name: str
    client_id: str
    amount: float
    issue_date: datetime
    due_date: datetime
    status: str = Field(..., description="'paid', 'pending', or 'bounced'")
    days_overdue: int = 0
    
class CloudSpend(BaseModel):
    provider: str
    monthly_budget: float
    current_month_spend: float
    last_week_avg: float
    this_week_spend: float
    yesterday_spend: float
    today_spend: float

class Subscription(BaseModel):
    service: str
    cost_per_seat: float
    total_seats: int
    active_seats: int
    last_login_avg_days: int

# ─── MOCK DATA STORE ─────────────────────────────────────────────────

class FinanceStore:
    def __init__(self):
        now = datetime.now()
        
        # Invoices (Mixing healthy, pending, and dangerously overdue/bounced)
        self.invoices: list[Invoice] = [
            Invoice(
                id="INV-001", client_name="Acme Corp", client_id="client-001",
                amount=45000.0, issue_date=now - timedelta(days=10),
                due_date=now + timedelta(days=20), status="pending"
            ),
            Invoice(
                id="INV-002", client_name="Nexus Retail", client_id="client-002",
                amount=120000.0, issue_date=now - timedelta(days=60),
                due_date=now - timedelta(days=30), status="bounced",
                days_overdue=30
            ),
            Invoice(
                id="INV-003", client_name="TechVista", client_id="client-003",
                amount=18500.0, issue_date=now - timedelta(days=45),
                due_date=now - timedelta(days=15), status="pending",
                days_overdue=15
            ),
            Invoice(
                id="INV-004", client_name="Global Industries", client_id="client-004",
                amount=85000.0, issue_date=now - timedelta(days=5),
                due_date=now + timedelta(days=25), status="paid"
            )
        ]

        # Cloud Spend (Tier 1 Baseline monitoring)
        self.cloud_spend: dict[str, CloudSpend] = {
            "AWS": CloudSpend(
                provider="AWS",
                monthly_budget=200000.0,
                current_month_spend=185000.0,  # 92% of budget (Warning territory)
                last_week_avg=50000.0,
                this_week_spend=70000.0,       # +40% week-over-week spike
                yesterday_spend=7000.0,
                today_spend=15000.0            # >2x daily baseline spike
            ),
            "GCP": CloudSpend(
                provider="GCP",
                monthly_budget=50000.0,
                current_month_spend=12000.0,   # Healthy
                last_week_avg=12000.0,
                this_week_spend=12500.0,
                yesterday_spend=1750.0,
                today_spend=1800.0
            )
        }

        # Subscriptions (Tier 2 Leak monitoring)
        self.subscriptions: list[Subscription] = [
            Subscription(
                service="Salesforce", cost_per_seat=12000.0,
                total_seats=20, active_seats=20, last_login_avg_days=2
            ),
            Subscription(
                service="Notion", cost_per_seat=800.0,
                total_seats=50, active_seats=20, last_login_avg_days=45  # 30 unused seats
            ),
            Subscription(
                service="Figma", cost_per_seat=3500.0,
                total_seats=15, active_seats=10, last_login_avg_days=28  # 5 unused seats
            )
        ]

        # Overall Bank Balance / Runvay baseline
        self.cash_balance = 4500000.0
        self.monthly_burn_rate = 850000.0

    # ─── DATA ACCESS METHODS ─────────────────────────────────────────

    def get_all_invoices(self) -> list[Invoice]:
        return self.invoices

    def get_overdue_invoices(self) -> list[Invoice]:
        return [i for i in self.invoices if i.days_overdue > 0 or i.status == "bounced"]

    def get_cloud_spend(self) -> dict[str, CloudSpend]:
        return self.cloud_spend

    def get_all_subscriptions(self) -> list[Subscription]:
        return self.subscriptions

    def get_financial_summary(self) -> dict:
        total_receivables = sum(i.amount for i in self.invoices if i.status != "paid")
        overdue_receivables = sum(i.amount for i in self.invoices if i.days_overdue > 0 or i.status == "bounced")
        
        return {
            "cash_balance": self.cash_balance,
            "monthly_burn_rate": self.monthly_burn_rate,
            "runway_months": round(self.cash_balance / self.monthly_burn_rate, 1),
            "total_receivables": total_receivables,
            "overdue_receivables": overdue_receivables
        }

# Global instance
finance_store = FinanceStore()
