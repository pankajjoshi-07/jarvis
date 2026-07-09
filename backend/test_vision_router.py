import unittest
import sys
import os
import base64
import httpx
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.routers.vision_router import (
    clean_response,
    capture_screen_base64,
    resolve_vision_model,
    describe_screen,
    http_client
)

class TestVisionRouter(unittest.TestCase):
    def test_clean_response(self):
        # Verify markdown characters are cleaned correctly
        raw_text = "**Screen Summary**: Here is a `code block` and *some* text. #header _italic_"
        cleaned = clean_response(raw_text)
        self.assertEqual(cleaned, "Screen Summary: Here is a code block and some text. header italic")

    @patch("mss.mss")
    def test_capture_screen_base64(self, mock_mss):
        # Mock mss screen grabber
        mock_instance = MagicMock()
        mock_mss.return_value.__enter__.return_value = mock_instance
        
        # Setup mock monitor list and grab
        mock_monitor = {"top": 0, "left": 0, "width": 100, "height": 100}
        mock_instance.monitors = [mock_monitor, mock_monitor]
        
        mock_grab = MagicMock()
        mock_grab.rgb = b"\x00\xff\x00" * 10000
        mock_grab.size = (100, 100)
        mock_instance.grab.return_value = mock_grab
        
        # Call capture
        b64_str = capture_screen_base64()
        self.assertTrue(isinstance(b64_str, str))
        self.assertGreater(len(b64_str), 0)

    @patch.object(http_client, "get")
    def test_resolve_vision_model_success_qwen(self, mock_get):
        # Mock /api/tags listing qwen2.5-vl
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "llama3:latest"},
                {"name": "qwen2.5-vl:latest"}
            ]
        }
        mock_get.return_value = mock_response

        resolved = resolve_vision_model()
        self.assertEqual(resolved, "qwen2.5-vl:latest")

    @patch.object(http_client, "get")
    def test_resolve_vision_model_success_llava(self, mock_get):
        # Mock /api/tags listing only llava
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "models": [
                {"name": "llava:7b"}
            ]
        }
        mock_get.return_value = mock_response

        resolved = resolve_vision_model()
        self.assertEqual(resolved, "llava:7b")

    @patch.object(http_client, "get")
    def test_resolve_vision_model_failure_fallback(self, mock_get):
        # Mock tags endpoint throwing exception
        mock_get.side_effect = Exception("Ollama not responding")
        resolved = resolve_vision_model()
        self.assertEqual(resolved, "qwen2.5vl")

    @patch("app.routers.vision_router.capture_screen_base64")
    @patch("app.routers.vision_router.resolve_vision_model")
    @patch.object(http_client, "post")
    def test_describe_screen_success(self, mock_post, mock_resolve, mock_capture):
        # Mock success path
        mock_capture.return_value = "fake_b64"
        mock_resolve.return_value = "qwen2.5-vl:latest"
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "**A browser window is open.**"
            }
        }
        mock_post.return_value = mock_response

        res = describe_screen("What is on my screen?")
        self.assertEqual(res, "A browser window is open.")
        self.assertEqual(mock_post.call_count, 1)

    @patch("app.routers.vision_router.capture_screen_base64")
    @patch("app.routers.vision_router.resolve_vision_model")
    @patch.object(http_client, "post")
    def test_describe_screen_fallback_404(self, mock_post, mock_resolve, mock_capture):
        # Mock first call returns 404, fallback call returns 200
        mock_capture.return_value = "fake_b64"
        mock_resolve.return_value = "qwen2.5vl"

        mock_404 = MagicMock()
        mock_404.status_code = 404
        
        mock_200 = MagicMock()
        mock_200.status_code = 200
        mock_200.json.return_value = {
            "message": {
                "role": "assistant",
                "content": "Description from fallback model."
            }
        }
        
        mock_post.side_effect = [mock_404, mock_200]

        res = describe_screen("Read the screen")
        self.assertEqual(res, "Description from fallback model.")
        self.assertEqual(mock_post.call_count, 2)
        
        # Verify second call model is llava
        second_call_payload = mock_post.call_args_list[1][1]["json"]
        self.assertEqual(second_call_payload["model"], "llava")

    @patch("app.routers.vision_router.capture_screen_base64")
    @patch("app.routers.vision_router.resolve_vision_model")
    @patch.object(http_client, "post")
    def test_describe_screen_connect_error(self, mock_post, mock_resolve, mock_capture):
        mock_capture.return_value = "fake_b64"
        mock_resolve.return_value = "qwen2.5-vl"
        mock_post.side_effect = httpx.ConnectError("Ollama offline")

        res = describe_screen("What is this?")
        self.assertEqual(res, "Ollama is not running.")

    @patch("app.routers.vision_router.capture_screen_base64")
    @patch("app.routers.vision_router.resolve_vision_model")
    @patch.object(http_client, "post")
    def test_describe_screen_timeout(self, mock_post, mock_resolve, mock_capture):
        mock_capture.return_value = "fake_b64"
        mock_resolve.return_value = "qwen2.5-vl"
        mock_post.side_effect = httpx.TimeoutException("Read timeout")

        res = describe_screen("Describe my window")
        self.assertEqual(res, "The vision model took too long to analyze the screen.")

if __name__ == "__main__":
    unittest.main()
