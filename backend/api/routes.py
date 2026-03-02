"""API Routes — REST endpoints for the Ops Agent and A2A protocol."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..agents.ops_agent import ops_agent
from ..a2a.protocol import a2a_protocol
from ..schemas.agent_message import A2AMessage
from ..data.task_store import task_store

router = APIRouter()


# ─── Ops Agent Endpoints ───────────────────────────────────────────

@router.get("/ops/status")
async def get_ops_status():
    """Get the current Ops Agent status."""
    return ops_agent.get_status()


@router.get("/ops/findings")
async def get_ops_findings(limit: int = 50):
    """Get recent findings from the Ops Agent."""
    return {"findings": ops_agent.get_findings(limit)}


@router.get("/ops/alerts")
async def get_ops_alerts(limit: int = 30):
    """Get recent alerts from the Ops Agent."""
    return {"alerts": ops_agent.get_alerts(limit)}


@router.get("/ops/escalations")
async def get_ops_escalations():
    """Get all escalations."""
    return {"escalations": ops_agent.get_escalations()}


@router.get("/ops/metrics")
async def get_ops_metrics():
    """Get operational metrics for the dashboard."""
    return ops_agent.get_metrics()


@router.post("/ops/scan")
async def trigger_ops_scan():
    """Trigger a manual Ops Agent scan."""
    result = await ops_agent.run_scan()
    return {"status": "scan_completed", "result": result}


class ResolveRequest(BaseModel):
    escalation_id: str
    notes: str = ""


@router.post("/ops/escalations/resolve")
async def resolve_escalation(req: ResolveRequest):
    """Resolve an escalation."""
    success = ops_agent.resolve_escalation(req.escalation_id, req.notes)
    if not success:
        raise HTTPException(status_code=404, detail="Escalation not found")
    return {"status": "resolved", "id": req.escalation_id}


class DismissRequest(BaseModel):
    escalation_id: str


@router.post("/ops/escalations/dismiss")
async def dismiss_escalation(req: DismissRequest):
    """Dismiss an escalation."""
    success = ops_agent.dismiss_escalation(req.escalation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Escalation not found")
    return {"status": "dismissed", "id": req.escalation_id}


# ─── Task Data Endpoints ──────────────────────────────────────────

@router.get("/tasks/summary")
async def get_task_summary():
    """Get task summary statistics."""
    return task_store.get_summary_stats()


@router.get("/tasks/overdue")
async def get_overdue_tasks():
    """Get tasks that are overdue while in-progress."""
    tasks = task_store.get_overdue_in_progress()
    return {
        "count": len(tasks),
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "assignee": t.assignee,
                "team": t.team,
                "days_allotted": t.days_allotted,
                "elapsed_days": t.elapsed_days,
                "days_overdue": t.days_overdue,
                "priority": t.priority,
            }
            for t in tasks
        ],
    }


@router.get("/tasks/blocked")
async def get_blocked_tasks():
    """Get blocked tasks."""
    tasks = task_store.get_blocked_tasks()
    return {
        "count": len(tasks),
        "tasks": [
            {
                "id": t.id,
                "title": t.title,
                "assignee": t.assignee,
                "team": t.team,
                "dependencies": t.dependencies,
            }
            for t in tasks
        ],
    }


# ─── A2A Protocol Endpoints ───────────────────────────────────────

class SendMessageRequest(BaseModel):
    from_agent: str
    to_agent: str
    message_type: str = "alert"
    content: str
    severity: str = "medium"
    metadata: dict = {}


@router.post("/a2a/send")
async def send_a2a_message(req: SendMessageRequest):
    """Send an A2A message between agents."""
    msg = A2AMessage(
        from_agent=req.from_agent,
        to_agent=req.to_agent,
        message_type=req.message_type,
        content=req.content,
        severity=req.severity,
        metadata=req.metadata,
    )
    success, result = a2a_protocol.send_message(msg)
    if not success:
        raise HTTPException(status_code=400, detail=result)
    return {"status": "sent", "message_id": result}


@router.get("/a2a/log")
async def get_a2a_log():
    """Get the full A2A message log."""
    return {"messages": a2a_protocol.get_full_log()}


@router.get("/a2a/log/{agent_id}")
async def get_a2a_log_for_agent(agent_id: str):
    """Get A2A messages for a specific agent."""
    return {"messages": a2a_protocol.get_log_for_agent(agent_id)}


@router.get("/a2a/stats")
async def get_a2a_stats():
    """Get A2A protocol statistics."""
    return a2a_protocol.get_stats()
