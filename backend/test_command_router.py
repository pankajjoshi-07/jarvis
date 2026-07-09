import unittest
import sys
import os
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.voice.command_router import find_executable, route_command, close_application

class TestCommandRouter(unittest.TestCase):
    def test_find_chrome_executable(self):
        # We know chrome.exe exists in the system Program Files under Windows
        chrome_path = find_executable("chrome.exe")
        self.assertIsNotNone(chrome_path)
        self.assertTrue(os.path.exists(chrome_path))
        self.assertIn("chrome.exe", chrome_path.lower())

    def test_find_notepad_executable(self):
        # notepad.exe is generally in system path / Windows directory
        notepad_path = find_executable("notepad.exe")
        self.assertIsNotNone(notepad_path)
        self.assertTrue(os.path.exists(notepad_path))
        self.assertIn("notepad.exe", notepad_path.lower())

    @patch('app.automation.application_controller.psutil.process_iter')
    def test_close_application_logic(self, mock_process_iter):
        # Create a mock process with name "notepad.exe"
        mock_proc = MagicMock()
        mock_proc.info = {'name': 'notepad.exe'}
        
        # Iteration returns the mock notepad process
        mock_process_iter.return_value = [mock_proc]
        
        # Test close_application directly
        res = close_application("notepad.exe")
        self.assertTrue(res)
        mock_proc.terminate.assert_called_once()

    @patch('app.automation.application_controller.psutil.process_iter')
    def test_close_app_not_running(self, mock_process_iter):
        # Iteration returns empty list (nothing running)
        mock_process_iter.return_value = []
        
        # Test close_application directly
        res = close_application("chrome.exe")
        self.assertFalse(res) # Returns False if no process is running

    @patch('app.voice.command_router.close_application')
    def test_all_close_commands_routing(self, mock_close_app):
        mock_close_app.return_value = True
        
        close_tests = [
            ("close chrome", "chrome.exe"),
            ("close edge", "msedge.exe"),
            ("close firefox", "firefox.exe"),
            ("close brave", "brave.exe"),
            ("close opera", "opera.exe"),
            ("close vscode", "Code.exe"),
            ("close notepad", "notepad.exe"),
            ("close calculator", "calc.exe"),
            ("close explorer", "explorer.exe"),
            ("close settings", "ms-settings:"),
            ("close setting", "ms-settings:"),
        ]
        
        for cmd_input, expected_exe in close_tests:
            with self.subTest(cmd=cmd_input):
                res = route_command(cmd_input)
                self.assertTrue(res)
                mock_close_app.assert_called_with(expected_exe)
                mock_close_app.reset_mock()

if __name__ == "__main__":
    unittest.main()
