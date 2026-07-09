import unittest
import sys
from unittest.mock import patch

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.routers.desktop_router import route_desktop_command

class TestDesktopRouter(unittest.TestCase):
    @patch('app.routers.desktop_router.application_controller')
    def test_desktop_control_routing(self, mock_ac):
        mock_ac.minimize_application.return_value = True
        mock_ac.maximize_application.return_value = True
        mock_ac.restore_application.return_value = True
        mock_ac.focus_application.return_value = True

        self.assertTrue(route_desktop_command("Minimize Chrome"))
        mock_ac.minimize_application.assert_called_with("Chrome")

        self.assertTrue(route_desktop_command("Maximize VS Code"))
        mock_ac.maximize_application.assert_called_with("VS Code")

        self.assertTrue(route_desktop_command("Restore Notepad"))
        mock_ac.restore_application.assert_called_with("Notepad")

        self.assertTrue(route_desktop_command("Focus Calculator"))
        mock_ac.focus_application.assert_called_with("Calculator")

        self.assertTrue(route_desktop_command("Switch to Explorer"))
        mock_ac.focus_application.assert_any_call("Explorer")

        # Future-proof parsing checks
        self.assertTrue(route_desktop_command("Please minimize Chrome"))
        mock_ac.minimize_application.assert_called_with("Chrome")

        self.assertTrue(route_desktop_command("Can you maximize VS Code"))
        mock_ac.maximize_application.assert_called_with("VS Code")

        self.assertTrue(route_desktop_command("Bring Chrome to front"))
        mock_ac.focus_application.assert_called_with("Chrome")

        self.assertTrue(route_desktop_command("Show Notepad"))
        mock_ac.focus_application.assert_called_with("Notepad")

        self.assertTrue(route_desktop_command("Activate Calculator"))
        mock_ac.focus_application.assert_called_with("Calculator")

        # Nested leading and trailing cleaner checks
        self.assertTrue(route_desktop_command("Can you please maximize Google Chrome for me"))
        mock_ac.maximize_application.assert_called_with("Google Chrome")

    def test_unmatched_desktop_command(self):
        self.assertFalse(route_desktop_command("open chrome"))
        self.assertFalse(route_desktop_command("close chrome"))

if __name__ == "__main__":
    unittest.main()
