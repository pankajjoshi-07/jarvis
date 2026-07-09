"""
Aegis AI Episodic Memory System.
Stores execution logs of past tasks, screenshots, actions, and results.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime


class EpisodicEntry:
    """Represents a single episodic checkpoint block."""
    def __init__(self, task_id: str, prompt: str, steps: List[Dict[str, Any]], screenshot_ref: Optional[str] = None) -> None:
        self.timestamp = datetime.utcnow()
        self.task_id = task_id
        self.prompt = prompt
        self.steps = steps
        self.screenshot_ref = screenshot_ref


class EpisodicMemory:
    """
    Manages search queries and additions of episodic workflow entries.
    """

    async def add_episode(self, episode: EpisodicEntry) -> None:
        """Saves episodic data to local database storage."""
        pass

    async def query_episodes(self, query: str, limit: int = 10) -> List[EpisodicEntry]:
        """Queries relational records matching past execution logs."""
        # Stub returns empty list
        return []
