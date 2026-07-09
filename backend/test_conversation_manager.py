import unittest
import sys
import os
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.voice.conversation_manager import ConversationManager, VoiceState
from app.voice.intent_router import Intent, IntentResult

class TestConversationManager(unittest.TestCase):
    def setUp(self):
        # Create a mock objects for components
        self.mock_wakeword = MagicMock()
        self.mock_tts = MagicMock()
        
        # Instantiate ConversationManager with mocked components
        with patch('app.voice.conversation_manager.WakeWordService', return_value=self.mock_wakeword), \
             patch('app.voice.conversation_manager.TTSService', return_value=self.mock_tts):
            self.manager = ConversationManager()

    @patch('app.voice.conversation_manager.classify_intent_result')
    @patch('app.voice.conversation_manager.browser_router')
    @patch('app.voice.conversation_manager.dispatch')
    def test_browser_automation_routing(self, mock_dispatch, mock_browser_router, mock_classify):
        # Setup mock behavior
        mock_classify.return_value = IntentResult(Intent.BROWSER_AUTOMATION, 0.99, "Test reason")
        mock_browser_router.search.return_value = True
        self.mock_wakeword.transcribe.return_value = "Open YouTube"

        # Mock the recording to run once and then stop the manager loop
        call_count = 0
        def mock_record(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return b"fake_audio_data"
            else:
                self.manager._running = False
                return None

        self.manager._record_user_command = mock_record
        self.manager._running = True

        # Run the handle trigger block
        mock_callback = MagicMock()
        self.manager._handle_wake_trigger(mock_callback)

        # Assertions
        mock_browser_router.search.assert_called_once_with("Open YouTube")
        mock_dispatch.assert_not_called()
        self.mock_tts.speak.assert_any_call("Yes?", block=True)
        # Ensure we didn't output error prompt "Sorry, I didn't understand that."
        for call in self.mock_tts.speak.call_args_list:
            self.assertNotEqual(call[0][0], "Sorry, I didn't understand that.")

    @patch('app.voice.conversation_manager.classify_intent_result')
    @patch('app.voice.conversation_manager.browser_router')
    @patch('app.voice.conversation_manager.dispatch')
    def test_browser_automation_routing_failure(self, mock_dispatch, mock_browser_router, mock_classify):
        # Setup mock behavior for search failure (returns False)
        mock_classify.return_value = IntentResult(Intent.BROWSER_AUTOMATION, 0.99, "Test reason")
        mock_browser_router.search.return_value = False
        self.mock_wakeword.transcribe.return_value = "Open YouTube"

        call_count = 0
        def mock_record(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count == 1:
                return b"fake_audio_data"
            else:
                self.manager._running = False
                return None

        self.manager._record_user_command = mock_record
        self.manager._running = True

        # Run the handle trigger block
        mock_callback = MagicMock()
        self.manager._handle_wake_trigger(mock_callback)

        # Assertions
        mock_browser_router.search.assert_called_once_with("Open YouTube")
        # Ensure it spoke the error prompt on failure
        self.mock_tts.speak.assert_any_call("Sorry, I didn't understand that.", block=True)

if __name__ == "__main__":
    unittest.main()
