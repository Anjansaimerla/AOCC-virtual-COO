"""A2A Router — High-level message dispatch helpers."""

from ..schemas.agent_message import A2AMessage
from .protocol import a2a_protocol


def send_alert(from_agent: str, to_agent: str, content: str, severity: str = "medium", metadata: dict = None):
    """Convenience function to send an alert between agents."""
    msg = A2AMessage(
        from_agent=from_agent,
        to_agent=to_agent,
        message_type="alert",
        content=content,
        severity=severity,
        metadata=metadata or {},
    )
    return a2a_protocol.send_message(msg)


def send_info(from_agent: str, to_agent: str, content: str, metadata: dict = None):
    """Send an informational message between agents."""
    msg = A2AMessage(
        from_agent=from_agent,
        to_agent=to_agent,
        message_type="info",
        content=content,
        severity="low",
        metadata=metadata or {},
    )
    return a2a_protocol.send_message(msg)


def send_request(from_agent: str, to_agent: str, content: str, severity: str = "medium", metadata: dict = None):
    """Send a request that expects a response."""
    msg = A2AMessage(
        from_agent=from_agent,
        to_agent=to_agent,
        message_type="request",
        content=content,
        severity=severity,
        metadata=metadata or {},
    )
    return a2a_protocol.send_message(msg)


def broadcast(from_agent: str, content: str, severity: str = "medium", exclude: list[str] = None):
    """Broadcast a message from one agent to all others."""
    targets = {"ops", "sales", "support", "finance"} - {from_agent}
    if exclude:
        targets -= set(exclude)

    results = []
    for target in targets:
        success, result = send_alert(from_agent, target, content, severity)
        results.append({"to": target, "success": success, "result": result})
    return results
