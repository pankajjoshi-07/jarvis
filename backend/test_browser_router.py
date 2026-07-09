import unittest
import sys
from unittest.mock import patch, MagicMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

import app.routers.browser_router as browser_router

class TestBrowserRouter(unittest.TestCase):
    @patch("app.routers.browser_router.controller")
    @patch("app.routers.browser_router.run_async")
    def test_search_routing(self, mock_run_async, mock_controller):
        mock_run_async.return_value = True

        # 1. Test Open YouTube
        res = browser_router.search("Open YouTube")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.open_url.assert_called_once_with("https://www.youtube.com")
        
        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.open_url.reset_mock()

        # 2. Test Open Google
        res = browser_router.search("please open google now")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.open_url.assert_called_once_with("https://www.google.com")

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.open_url.reset_mock()

        # 3. Test Open GitHub
        res = browser_router.search("open github")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.open_url.assert_called_once_with("https://www.github.com")

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.open_url.reset_mock()

        # 4. Test Search YouTube for query
        res = browser_router.search("Search YouTube for lofi beats")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.youtube_search.assert_called_once_with("lofi beats")

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.youtube_search.reset_mock()

        # 5. Test Search GitHub for query
        res = browser_router.search("Search GitHub for python")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.github_search.assert_called_once_with("python")

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.github_search.reset_mock()

        # 6. Test Generic Search query
        res = browser_router.search("Search for latest technology news")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.google_search.assert_called_once_with("latest technology news")

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.google_search.reset_mock()

        # 7. Test New Tab
        res = browser_router.search("please open a new tab")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.new_tab.assert_called_once()

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.new_tab.reset_mock()

        # 8. Test Close Tab
        res = browser_router.search("close tab")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.close_tab.assert_called_once()

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.close_tab.reset_mock()

        # 9. Test Refresh
        res = browser_router.search("refresh page")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.refresh.assert_called_once()

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.refresh.reset_mock()

        # 10. Test Back
        res = browser_router.search("navigate back")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.back.assert_called_once()

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.back.reset_mock()

        # 11. Test Forward
        res = browser_router.search("go forward")
        self.assertTrue(res)
        mock_run_async.assert_called_once()
        mock_controller.forward.assert_called_once()

        # Clear mock calls
        mock_run_async.reset_mock()
        mock_controller.forward.reset_mock()

        # 12. Unmatched fallback returns False
        res = browser_router.search("who is Nikola Tesla")
        self.assertFalse(res)
        mock_run_async.assert_not_called()

    def test_shutdown(self):
        # Call shutdown to verify clean exit logic doesn't crash
        try:
            browser_router.shutdown()
        except Exception as e:
            self.fail(f"shutdown() crashed with exception: {e}")

if __name__ == "__main__":
    unittest.main()
