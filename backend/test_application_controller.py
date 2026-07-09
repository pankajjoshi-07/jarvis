import unittest
import sys
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.automation.application_controller import (
    open_application,
    close_application,
    focus_application,
    minimize_application,
    maximize_application,
    restore_application,
    is_running,
)

class TestApplicationController(unittest.TestCase):
    @patch('app.automation.application_controller.os.startfile')
    @patch('app.automation.application_controller.find_executable_path')
    def test_open_chrome(self, mock_find, mock_startfile):
        mock_find.return_value = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
        self.assertTrue(open_application("chrome.exe"))
        mock_startfile.assert_called_once_with("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")

    @patch('app.automation.application_controller.psutil.process_iter')
    def test_close_chrome(self, mock_process_iter):
        mock_proc = MagicMock()
        mock_proc.info = {'name': 'chrome.exe'}
        mock_process_iter.return_value = [mock_proc]
        self.assertTrue(close_application("chrome.exe"))
        mock_proc.terminate.assert_called_once()

    @patch('app.automation.application_controller.get_hwnd_by_app_name')
    @patch('app.automation.application_controller.win32gui')
    def test_close_settings_success(self, mock_win32gui, mock_get_hwnd):
        mock_get_hwnd.return_value = 12345
        self.assertTrue(close_application("settings"))
        mock_win32gui.PostMessage.assert_called_once_with(12345, 16, 0, 0) # win32con.WM_CLOSE is 16

    @patch('app.automation.application_controller.get_hwnd_by_app_name')
    def test_close_settings_not_running(self, mock_get_hwnd):
        mock_get_hwnd.return_value = None
        self.assertFalse(close_application("settings"))

    @patch('app.automation.application_controller.get_hwnd_by_app_name')
    @patch('app.automation.application_controller.win32gui')
    def test_minimize_maximize_restore_chrome(self, mock_win32gui, mock_get_hwnd):
        mock_get_hwnd.return_value = 12345
        
        self.assertTrue(minimize_application("chrome.exe"))
        mock_win32gui.ShowWindow.assert_any_call(12345, 6) # SW_MINIMIZE is 6

        self.assertTrue(maximize_application("chrome.exe"))
        mock_win32gui.ShowWindow.assert_any_call(12345, 3) # SW_MAXIMIZE is 3

        self.assertTrue(restore_application("chrome.exe"))
        mock_win32gui.ShowWindow.assert_any_call(12345, 9) # SW_RESTORE is 9

    @patch('app.automation.application_controller.get_hwnd_by_app_name')
    @patch('app.automation.application_controller.Application')
    def test_focus_chrome(self, mock_app_class, mock_get_hwnd):
        mock_get_hwnd.return_value = 12345
        mock_app_instance = MagicMock()
        mock_app_class.return_value = mock_app_instance
        mock_app_instance.connect.return_value = mock_app_instance
        
        self.assertTrue(focus_application("chrome.exe"))
        mock_app_instance.connect.assert_called_once_with(handle=12345)
        mock_app_instance.window.assert_called_once_with(handle=12345)

    def test_alias_word_boundary_matching(self):
        from app.automation.application_registry import resolve_to_canonical_app
        # "chromedriver" should NOT match "chrome" because of word boundary rule
        self.assertIsNone(resolve_to_canonical_app("chromedriver"))
        # "google chrome" should match "chrome"
        self.assertEqual(resolve_to_canonical_app("google chrome"), "chrome")
        # "my chrome browser" should match "chrome"
        self.assertEqual(resolve_to_canonical_app("my chrome browser"), "chrome")

if __name__ == "__main__":
    unittest.main()
