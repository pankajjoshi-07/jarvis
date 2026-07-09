import unittest
import sys
import os
from unittest.mock import patch, MagicMock
import httpx

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.routers.ai_router import chat, http_client, DEFAULT_MODEL, BACKUP_MODEL

class TestAiRouter(unittest.TestCase):
    @patch.object(http_client, "post")
    def test_chat_success_default_model(self, mock_post):
        # Setup mock response for successful generation on default model
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "**Hello**, how can I help you `today`? #info"
            }
        }
        mock_post.return_value = mock_response

        # Execute
        res = chat("Hello")
        
        # Verify markdown cleaning works
        self.assertEqual(res, "Hello, how can I help you today? info")
        
        # Verify default model was queried
        called_json = mock_post.call_args[1]["json"]
        self.assertEqual(called_json["model"], DEFAULT_MODEL)
        self.assertEqual(called_json["messages"][-1]["content"], "Hello")

    @patch.object(http_client, "post")
    def test_chat_fallback_backup_model(self, mock_post):
        # First call (default model) returns 404, second call (backup model) returns 200
        mock_404 = MagicMock()
        mock_404.status_code = 404

        mock_200 = MagicMock()
        mock_200.status_code = 200
        mock_200.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Response using backup model."
            }
        }

        mock_post.side_effect = [mock_404, mock_200]

        res = chat("Query backup")
        self.assertEqual(res, "Response using backup model.")
        self.assertEqual(mock_post.call_count, 2)
        
        # Second call JSON payload uses BACKUP_MODEL
        second_call_json = mock_post.call_args_list[1][1]["json"]
        self.assertEqual(second_call_json["model"], BACKUP_MODEL)

    @patch.object(http_client, "post")
    def test_chat_error_500(self, mock_post):
        mock_500 = MagicMock()
        mock_500.status_code = 500
        mock_post.return_value = mock_500

        res = chat("Generate a story")
        self.assertEqual(res, "Local AI model failed to generate a response.")

    @patch.object(http_client, "post")
    def test_chat_timeout_and_retry(self, mock_post):
        # First attempt times out, second attempt succeeds
        mock_success = MagicMock()
        mock_success.status_code = 200
        mock_success.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Success after timeout retry."
            }
        }

        mock_post.side_effect = [httpx.TimeoutException("Read timeout"), mock_success]

        res = chat("Retry after timeout")
        self.assertEqual(res, "Success after timeout retry.")
        self.assertEqual(mock_post.call_count, 2)

    @patch.object(http_client, "post")
    def test_chat_timeout_failure(self, mock_post):
        # Both attempts time out
        mock_post.side_effect = [httpx.TimeoutException("Timeout"), httpx.TimeoutException("Timeout")]

        res = chat("Time me out")
        self.assertEqual(res, "The AI model took too long to respond.")
        self.assertEqual(mock_post.call_count, 2)

    @patch.object(http_client, "post")
    def test_chat_connect_error(self, mock_post):
        # Both attempts fail with ConnectError
        mock_post.side_effect = [httpx.ConnectError("No ollama"), httpx.ConnectError("No ollama")]

        res = chat("Is ollama up?")
        self.assertEqual(res, "Ollama is not running.")
        self.assertEqual(mock_post.call_count, 2)

    @patch.object(http_client, "post")
    def test_chat_history_passing(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {"role": "assistant", "content": "Sure Pankaj."}
        }
        mock_post.return_value = mock_response

        # Pass custom history list
        history = [
            {"role": "user", "content": "My name is Pankaj"},
            {"role": "assistant", "content": "Nice to meet you Pankaj."}
        ]
        
        res = chat("What is my name?", history=history)
        self.assertEqual(res, "Sure Pankaj.")

        # Verify call arguments contain history
        called_json = mock_post.call_args[1]["json"]
        called_messages = called_json["messages"]
        self.assertEqual(len(called_messages), 4) # system + 2 history messages + 1 user message
        self.assertEqual(called_messages[1]["content"], "My name is Pankaj")
        self.assertEqual(called_messages[2]["content"], "Nice to meet you Pankaj.")

    def test_env_selection(self):
        # Verify default constant models are read from env or defaults
        with patch.dict(os.environ, {
            "OLLAMA_HOST": "http://ollama-env:11434",
            "OLLAMA_DEFAULT_MODEL": "env-model:latest",
            "OLLAMA_BACKUP_MODEL": "env-backup:latest"
        }):
            # Reload module parameters or manually test env overrides
            import importlib
            import app.routers.ai_router
            importlib.reload(app.routers.ai_router)
            
            self.assertEqual(app.routers.ai_router.OLLAMA_HOST, "http://ollama-env:11434")
            self.assertEqual(app.routers.ai_router.DEFAULT_MODEL, "env-model:latest")
            self.assertEqual(app.routers.ai_router.BACKUP_MODEL, "env-backup:latest")
        
        # Restore normal imports
        import importlib
        import app.routers.ai_router
        importlib.reload(app.routers.ai_router)

if __name__ == "__main__":
    unittest.main()
