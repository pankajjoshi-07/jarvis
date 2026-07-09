"""
Aegis AI Memory Manager.
Handles thread-safe short-term conversation logs and long-term user preferences
using JSON persistence.
"""

import os
import json
import threading
from typing import Optional, List, Dict, Any

# Path to the JSON persistence file
MEMORY_FILE_PATH = os.path.join(os.path.dirname(__file__), "memory_store.json")

class MemoryManager:
    """Thread-safe persistent short-term and long-term memory controller."""
    
    def __init__(self, file_path: Optional[str] = None):
        self.file_path = file_path or MEMORY_FILE_PATH
        self.lock = threading.RLock()
        self._load_data()

    def _load_data(self) -> None:
        """Loads memory parameters from local JSON database file."""
        with self.lock:
            if not os.path.exists(self.file_path):
                self.data = {
                    "short_term": [],
                    "long_term": {}
                }
                self._save_data()
            else:
                try:
                    with open(self.file_path, "r", encoding="utf-8") as f:
                        self.data = json.load(f)
                        # Assure base structure exists
                        if "short_term" not in self.data:
                            self.data["short_term"] = []
                        if "long_term" not in self.data:
                            self.data["long_term"] = {}
                except Exception:
                    self.data = {
                        "short_term": [],
                        "long_term": {}
                    }
                    self._save_data()

    def _save_data(self) -> None:
        """Saves current memory structures back to persistent storage."""
        with self.lock:
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)

    def remember(self, key: str, value: Any) -> None:
        """Saves values into long-term configuration mapping."""
        with self.lock:
            self.data["long_term"][key] = value
            self._save_data()

    def recall(self, key: str) -> Any:
        """Recalls a configured key from long-term memory."""
        with self.lock:
            return self.data["long_term"].get(key)

    def add_conversation(self, role: str, message: str) -> None:
        """Adds a message turn to short-term sliding conversation context (max 20)."""
        with self.lock:
            self.data["short_term"].append({"role": role, "content": message})
            if len(self.data["short_term"]) > 20:
                self.data["short_term"] = self.data["short_term"][-20:]
            self._save_data()

    def get_recent_history(self, limit: int = 10) -> List[Dict[str, str]]:
        """Retrieves a subset of recent conversation turns."""
        with self.lock:
            history = self.data["short_term"]
            return history[-limit:]

    def clear_short_memory(self) -> None:
        """Clears short-term conversational context."""
        with self.lock:
            self.data["short_term"] = []
            self._save_data()

    def clear_all(self) -> None:
        """Resets both short-term logs and long-term preferences."""
        with self.lock:
            self.data = {
                "short_term": [],
                "long_term": {}
            }
            self._save_data()

# Expose global singleton instance functions
_global_manager = MemoryManager()

def remember(key: str, value: Any) -> None:
    """Saves values into long-term configuration mapping."""
    _global_manager.remember(key, value)

def recall(key: str) -> Any:
    """Recalls a configured key from long-term memory."""
    return _global_manager.recall(key)

def add_conversation(role: str, message: str) -> None:
    """Adds a message turn to short-term sliding conversation context (max 20)."""
    _global_manager.add_conversation(role, message)

def get_recent_history(limit: int = 10) -> List[Dict[str, str]]:
    """Retrieves a subset of recent conversation turns."""
    return _global_manager.get_recent_history(limit)

def clear_short_memory() -> None:
    """Clears short-term conversational context."""
    _global_manager.clear_short_memory()

def clear_all() -> None:
    """Resets both short-term logs and long-term preferences."""
    _global_manager.clear_all()
