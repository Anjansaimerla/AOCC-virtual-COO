"""Sales API Routes — REST endpoints for the Sales Agent.

Dedicated route file for clean separation from Ops routes.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..agents.sales_agent import sales_agent

sales_router = APIRouter()


# ─── Status & Metrics ──────────────────────────────────────────

@sales_router.get("/sales/status")
async def get_sales_status():
    """Get the current Sales Agent status."""
    return sales_agent.get_status()


@sales_router.get("/sales/metrics")
async def get_sales_metrics():
    """Get sales dashboard metrics."""
    return sales_agent.get_metrics()


# ─── Leads ─────────────────────────────────────────────────────

@sales_router.get("/sales/leads")
async def get_all_leads():
    """Get all leads with priority tier and computed properties."""
    leads = sales_agent.get_leads()
    return {"count": len(leads), "leads": leads}


@sales_router.get("/sales/leads/hot")
async def get_hot_leads():
    """Get hot leads only (score 85+)."""
    leads = sales_agent.get_hot_leads()
    return {"count": len(leads), "leads": leads}


# ─── Deals ─────────────────────────────────────────────────────

@sales_router.get("/sales/deals")
async def get_all_deals():
    """Get all deals with risk flags."""
    deals = sales_agent.get_deals()
    return {"count": len(deals), "deals": deals}


@sales_router.get("/sales/deals/at-risk")
async def get_at_risk_deals():
    """Get at-risk and stagnant deals."""
    deals = sales_agent.get_at_risk_deals()
    return {"count": len(deals), "deals": deals}


# ─── Follow-ups ────────────────────────────────────────────────

@sales_router.get("/sales/followups/overdue")
async def get_overdue_followups():
    """Get overdue follow-ups with suggested actions."""
    followups = sales_agent.get_overdue_followups()
    return {"count": len(followups), "followups": followups}


# ─── Intelligence ──────────────────────────────────────────────

@sales_router.get("/sales/recommendations")
async def get_recommendations():
    """Get latest action recommendations."""
    recs = sales_agent.get_recommendations()
    return {"count": len(recs), "recommendations": recs}


@sales_router.get("/sales/findings")
async def get_sales_findings(limit: int = 50):
    """Get recent findings from the Sales Agent."""
    return {"findings": sales_agent.get_findings(limit)}


@sales_router.get("/sales/alerts")
async def get_sales_alerts(limit: int = 30):
    """Get recent alerts from the Sales Agent."""
    return {"alerts": sales_agent.get_alerts(limit)}


@sales_router.get("/sales/escalations")
async def get_sales_escalations():
    """Get all sales escalations."""
    return {"escalations": sales_agent.get_escalations()}


# ─── Actions ───────────────────────────────────────────────────

@sales_router.post("/sales/scan")
async def trigger_sales_scan():
    """Trigger a manual Sales Agent scan."""
    result = await sales_agent.run_scan()
    return {"status": "scan_completed", "result": result}


class SalesResolveRequest(BaseModel):
    escalation_id: str
    notes: str = ""


@sales_router.post("/sales/escalations/resolve")
async def resolve_sales_escalation(req: SalesResolveRequest):
    """Resolve a sales escalation."""
    success = sales_agent.resolve_escalation(req.escalation_id, req.notes)
    if not success:
        raise HTTPException(status_code=404, detail="Escalation not found")
    return {"status": "resolved", "id": req.escalation_id}


class SalesDismissRequest(BaseModel):
    escalation_id: str


@sales_router.post("/sales/escalations/dismiss")
async def dismiss_sales_escalation(req: SalesDismissRequest):
    """Dismiss a sales escalation."""
    success = sales_agent.dismiss_escalation(req.escalation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Escalation not found")
    return {"status": "dismissed", "id": req.escalation_id}
