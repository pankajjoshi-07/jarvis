import unittest
import os
import sys
import threading
from typing import List

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.memory.memory_manager import MemoryManager

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "test_memory_store.json")

class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        # Create a clean test database instance
        self.manager = MemoryManager(file_path=TEST_DB_PATH)
        self.manager.clear_all()

    def tearDown(self):
        # Clean up database file after test runs
        if os.path.exists(TEST_DB_PATH):
            try:
                os.remove(TEST_DB_PATH)
            except Exception:
                pass

    def test_long_term_memory(self):
        # Test remembering preferences
        self.manager.remember("name", "Pankaj")
        self.manager.remember("preferred_editor", "vscode")
        self.manager.remember("timezone", "Asia/Kolkata")

        self.assertEqual(self.manager.recall("name"), "Pankaj")
        self.assertEqual(self.manager.recall("preferred_editor"), "vscode")
        self.assertEqual(self.manager.recall("timezone"), "Asia/Kolkata")
        self.assertIsNone(self.manager.recall("non_existent_key"))

    def test_short_term_memory_fifo_eviction(self):
        # Add 25 messages (exceeding limit of 20)
        for i in range(25):
            self.manager.add_conversation("user" if i % 2 == 0 else "assistant", f"Message {i}")

        # Verify list length is strictly capped at 20
        history = self.manager.get_recent_history(limit=50)
        self.assertEqual(len(history), 20)

        # Verify old entries were evicted (first should be "Message 5")
        self.assertEqual(history[0]["content"], "Message 5")
        self.assertEqual(history[-1]["content"], "Message 24")

    def test_get_recent_history_limit(self):
        # Add 5 messages
        for i in range(5):
            self.manager.add_conversation("user", f"Text {i}")

        history_3 = self.manager.get_recent_history(limit=3)
        self.assertEqual(len(history_3), 3)
        self.assertEqual(history_3[0]["content"], "Text 2")
        self.assertEqual(history_3[-1]["content"], "Text 4")

    def test_clear_short_memory(self):
        self.manager.remember("name", "Pankaj")
        self.manager.add_conversation("user", "Hello")

        self.manager.clear_short_memory()
        
        # Short-term is cleared, long-term is preserved
        self.assertEqual(len(self.manager.get_recent_history()), 0)
        self.assertEqual(self.manager.recall("name"), "Pankaj")

    def test_clear_all(self):
        self.manager.remember("name", "Pankaj")
        self.manager.add_conversation("user", "Hello")

        self.manager.clear_all()
        
        self.assertEqual(len(self.manager.get_recent_history()), 0)
        self.assertIsNone(self.manager.recall("name"))

    def test_thread_safety(self):
        # Test concurrent writes to long-term and short-term memory
        threads: List[threading.Thread] = []
        
        def worker(worker_id: int):
            for i in range(10):
                self.manager.remember(f"thread_key_{worker_id}_{i}", i)
                self.manager.add_conversation("user", f"Msg {worker_id} - {i}")

        # Spawn 5 parallel threads
        for t_idx in range(5):
            t = threading.Thread(target=worker, args=(t_idx,))
            threads.append(t)
            t.start()

        # Join all threads
        for t in threads:
            t.join()

        # Verify all thread writes succeeded and capped safely
        self.assertEqual(len(self.manager.get_recent_history(limit=50)), 20)
        self.assertEqual(self.manager.recall("thread_key_0_0"), 0)
        self.assertEqual(self.manager.recall("thread_key_4_9"), 9)

if __name__ == "__main__":
    unittest.main()
