"""A2A Events — Signal-based event types for inter-agent communication.

Agents emit signals. The A2A layer routes and logs them.
Agents do NOT call each other's logic directly.

Usage:
    from ..a2a.events import emit_deal_closed, emit_technical_blocker
    emit_deal_closed(deal_id="deal-010", value=280000, owner="Priya Kapoor")
"""

from .router import send_alert, send_info, send_request


# ─── Event Type Constants ───────────────────────────────────────

# Sales Agent → emits
DEAL_CLOSED = "deal_closed"
TECHNICAL_BLOCKER = "technical_blocker"
PRIORITIZE_FEATURE = "prioritize_feature"
DEAL_AT_RISK = "deal_at_risk"
LEAD_GOING_COLD = "lead_going_cold"

# Ops Agent → emits (Sales receives)
BLOCKER_RESOLVED = "blocker_resolved"
TASK_COMPLETED = "task_completed"
FEATURE_PRIORITIZED = "feature_prioritized"


# ─── Sales → Ops Emitters ──────────────────────────────────────

def emit_deal_closed(deal_id: str, title: str, value: float, owner: str):
    """Signal that a deal has been closed. Ops should create delivery task."""
    return send_info(
        from_agent="sales",
        to_agent="ops",
        content=f"🎉 Deal closed: {title} (₹{value:,.0f}) by {owner}. "
                f"Please create delivery/onboarding tasks.",
        metadata={
            "event": DEAL_CLOSED,
            "deal_id": deal_id,
            "title": title,
            "value": value,
            "owner": owner,
        },
    )


def emit_technical_blocker(deal_id: str, title: str, value: float, description: str):
    """Signal a deal blocked by a technical issue. Ops should prioritize fix."""
    severity = "critical" if value >= 500000 else "high"
    return send_alert(
        from_agent="sales",
        to_agent="ops",
        content=f"🚧 Technical blocker on deal: {title} (₹{value:,.0f}). "
                f"Issue: {description}. Needs engineering attention.",
        severity=severity,
        metadata={
            "event": TECHNICAL_BLOCKER,
            "deal_id": deal_id,
            "title": title,
            "value": value,
            "description": description,
        },
    )


def emit_prioritize_feature(deal_id: str, title: str, value: float, feature: str):
    """Sales asks Ops to fast-track a feature for a high-value deal."""
    return send_request(
        from_agent="sales",
        to_agent="ops",
        content=f"💎 High-value deal {title} (₹{value:,.0f}) needs feature: {feature}. "
                f"Requesting priority engineering allocation.",
        severity="high",
        metadata={
            "event": PRIORITIZE_FEATURE,
            "deal_id": deal_id,
            "title": title,
            "value": value,
            "feature": feature,
        },
    )


def emit_deal_at_risk(deal_id: str, title: str, value: float, reason: str):
    """Alert that a high-value deal is at risk."""
    return send_alert(
        from_agent="sales",
        to_agent="ops",
        content=f"⚠️ High-value deal at risk: {title} (₹{value:,.0f}). "
                f"Reason: {reason}.",
        severity="high" if value >= 500000 else "medium",
        metadata={
            "event": DEAL_AT_RISK,
            "deal_id": deal_id,
            "title": title,
            "value": value,
            "reason": reason,
        },
    )


# ─── Ops → Sales Emitters (for Ops Agent to use) ───────────────

def emit_blocker_resolved(deal_id: str, resolution: str):
    """Ops notifies Sales that a technical blocker has been resolved."""
    return send_info(
        from_agent="ops",
        to_agent="sales",
        content=f"✅ Technical blocker resolved for deal {deal_id}. "
                f"Resolution: {resolution}. Sales can proceed.",
        metadata={
            "event": BLOCKER_RESOLVED,
            "deal_id": deal_id,
            "resolution": resolution,
        },
    )


def emit_feature_prioritized(deal_id: str, feature: str, eta: str):
    """Ops confirms a feature has been prioritized with ETA."""
    return send_info(
        from_agent="ops",
        to_agent="sales",
        content=f"📋 Feature '{feature}' prioritized for deal {deal_id}. "
                f"ETA: {eta}. Keep the client updated.",
        metadata={
            "event": FEATURE_PRIORITIZED,
            "deal_id": deal_id,
            "feature": feature,
            "eta": eta,
        },
    )
