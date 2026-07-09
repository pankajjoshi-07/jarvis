"""
Aegis AI Conversation State Machine.
Tracks dialogue statuses, active prompt identifiers, and system lock flags.
"""


from typing import Optional


class ConversationState:
    """
    Maintains conversational state flags.
    """

    def __init__(self) -> None:
        self.state = "idle"
        self.active_goal_id: Optional[str] = None
        self.input_locked = False

    def update_state(self, new_state: str) -> None:
        """Transitions conversation state variables."""
        self.state = new_state
