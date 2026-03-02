"""A2A Protocol — Validates, routes, and logs inter-agent messages."""

from datetime import datetime
from ..schemas.agent_message import A2AMessage, A2AMessageLog
from ..core.logger import a2a_logger


class A2AProtocol:
    """Central A2A message handler. All inter-agent messages go through here."""

    def __init__(self):
        self.message_log: list[A2AMessageLog] = []
        self.agent_handlers: dict[str, callable] = {}  # Registered agent handlers
        self.message_queue: dict[str, list[A2AMessage]] = {
            "ops": [],
            "sales": [],
            "support": [],
            "finance": [],
        }

    # ─── Registration ──────────────────────────────────────────────

    def register_agent(self, agent_id: str, handler: callable):
        """Register an agent's message handler for routing."""
        self.agent_handlers[agent_id] = handler
        a2a_logger.info(f"Agent '{agent_id}' registered with A2A protocol")

    # ─── Send Message ──────────────────────────────────────────────

    def send_message(self, message: A2AMessage) -> tuple[bool, str]:
        """
        Validate, route, and log an A2A message.
        Returns (success, error_or_id).
        """
        # Step 1: Validate
        is_valid, error = self._validate(message)
        if not is_valid:
            a2a_logger.warning(f"REJECTED: {error} | from={message.from_agent} to={message.to_agent}")
            self._log_message(message, delivered=False, error=error)
            return False, error

        # Step 2: Log
        a2a_logger.info(
            f"MSG [{message.severity.upper()}] "
            f"{message.from_agent} → {message.to_agent} | "
            f"type={message.message_type} | "
            f"\"{message.content[:80]}{'...' if len(message.content) > 80 else ''}\""
        )

        # Step 3: Route
        delivered = self._route(message)
        self._log_message(message, delivered=delivered)

        return True, message.id

    # ─── Validate ──────────────────────────────────────────────────

    def _validate(self, message: A2AMessage) -> tuple[bool, str]:
        """Validate message schema and business rules."""
        return message.validate_message()

    # ─── Route ─────────────────────────────────────────────────────

    def _route(self, message: A2AMessage) -> bool:
        """Route message to target agent's handler or queue."""
        target = message.to_agent

        # If agent has a registered handler, deliver directly
        if target in self.agent_handlers:
            try:
                handler = self.agent_handlers[target]
                if hasattr(handler, 'handle_a2a_message'):
                    handler.handle_a2a_message(message)
                elif callable(handler):
                    handler(message)
                else:
                    raise TypeError(f"Handler for {target} cannot be called")
                a2a_logger.info(f"DELIVERED to '{target}' handler")
                return True
            except Exception as e:
                a2a_logger.error(f"DELIVERY FAILED to '{target}': {e}")
                return False

        # Otherwise, queue for later pickup
        if target in self.message_queue:
            self.message_queue[target].append(message)
            a2a_logger.info(f"QUEUED for '{target}' (agent not yet registered)")
            return True

        a2a_logger.warning(f"UNKNOWN target agent: '{target}'")
        return False

    # ─── Log ───────────────────────────────────────────────────────

    def _log_message(self, message: A2AMessage, delivered: bool, error: str | None = None):
        """Log every message with routing metadata."""
        log_entry = A2AMessageLog(
            message=message,
            routed_at=datetime.now(),
            delivered=delivered,
            delivery_error=error,
        )
        self.message_log.append(log_entry)

    # ─── Query ─────────────────────────────────────────────────────

    def get_messages_for(self, agent_id: str) -> list[A2AMessage]:
        """Get queued messages for a specific agent."""
        messages = self.message_queue.get(agent_id, [])
        # Clear queue after retrieval
        self.message_queue[agent_id] = []
        return messages

    def get_full_log(self) -> list[dict]:
        """Get the full message log as dicts."""
        return [
            {
                "id": entry.message.id,
                "from": entry.message.from_agent,
                "to": entry.message.to_agent,
                "type": entry.message.message_type,
                "content": entry.message.content,
                "severity": entry.message.severity,
                "timestamp": entry.message.timestamp.isoformat(),
                "delivered": entry.delivered,
                "error": entry.delivery_error,
            }
            for entry in self.message_log
        ]

    def get_log_for_agent(self, agent_id: str) -> list[dict]:
        """Get messages sent or received by a specific agent."""
        return [
            entry
            for entry in self.get_full_log()
            if entry["from"] == agent_id or entry["to"] == agent_id
        ]

    def get_stats(self) -> dict:
        """A2A protocol statistics."""
        total = len(self.message_log)
        delivered = sum(1 for m in self.message_log if m.delivered)
        failed = total - delivered
        return {
            "total_messages": total,
            "delivered": delivered,
            "failed": failed,
            "delivery_rate": round((delivered / total * 100), 1) if total > 0 else 100.0,
            "queued": {k: len(v) for k, v in self.message_queue.items()},
        }


# Singleton
a2a_protocol = A2AProtocol()
