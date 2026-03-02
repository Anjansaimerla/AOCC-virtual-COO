"""A2A message schema — defines the inter-agent communication format."""

from datetime import datetime
from typing import ClassVar, Optional
from pydantic import BaseModel, Field
import uuid


class A2AMessage(BaseModel):
    """A message sent between agents via the A2A protocol."""

    id: str = Field(default_factory=lambda: f"msg-{uuid.uuid4().hex[:10]}")
    from_agent: str  # Sender agent ID (e.g., "ops", "sales", "support", "finance")
    to_agent: str  # Target agent ID
    message_type: str  # "alert" | "info" | "request" | "response"
    content: str  # Message body
    severity: str = "medium"  # "critical" | "high" | "medium" | "low"
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: dict = Field(default_factory=dict)  # Extra context
    acknowledged: bool = False  # Whether the target agent processed it
    response_to: Optional[str] = None  # ID of message this responds to

    VALID_AGENTS: ClassVar[set] = {"ops", "sales", "support", "finance"}
    VALID_TYPES: ClassVar[set] = {"alert", "info", "request", "response"}
    VALID_SEVERITIES: ClassVar[set] = {"critical", "high", "medium", "low"}

    def validate_message(self) -> tuple[bool, str]:
        """Validate message fields. Returns (is_valid, error_message)."""
        if self.from_agent not in self.VALID_AGENTS:
            return False, f"Invalid sender: '{self.from_agent}'. Must be one of {self.VALID_AGENTS}"
        if self.to_agent not in self.VALID_AGENTS:
            return False, f"Invalid target: '{self.to_agent}'. Must be one of {self.VALID_AGENTS}"
        if self.from_agent == self.to_agent:
            return False, "Agent cannot send a message to itself"
        if self.message_type not in self.VALID_TYPES:
            return False, f"Invalid type: '{self.message_type}'. Must be one of {self.VALID_TYPES}"
        if self.severity not in self.VALID_SEVERITIES:
            return False, f"Invalid severity: '{self.severity}'. Must be one of {self.VALID_SEVERITIES}"
        if not self.content.strip():
            return False, "Message content cannot be empty"
        return True, ""


class A2AMessageLog(BaseModel):
    """A logged record of an A2A message with routing metadata."""

    message: A2AMessage
    routed_at: datetime = Field(default_factory=datetime.now)
    delivered: bool = False
    delivery_error: Optional[str] = None
