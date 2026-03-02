from fastapi import APIRouter
from backend.agents.finance_agent import finance_agent

router = APIRouter(prefix="/finance", tags=["Finance Agent"])

@router.get("/status")
def get_finance_status():
    """Get high-level status of the Finance Agent."""
    return finance_agent.get_status()

@router.get("/metrics")
def get_finance_metrics():
    """Get core financial KPIs."""
    return finance_agent.get_metrics()

@router.get("/findings")
def get_finance_findings(limit: int = 50):
    """Get recent financial findings and security alerts."""
    return finance_agent.get_findings(limit)

@router.get("/escalations")
def get_finance_escalations():
    """Get active financial escalations requiring approval/review."""
    return finance_agent.get_escalations()
