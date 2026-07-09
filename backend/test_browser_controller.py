import unittest
import sys
import os
import http.server
import threading
import socket
from unittest.mock import AsyncMock

# Ensure backend folder is in path
sys.path.append("c:/Users/Joshi/OneDrive/Desktop/agent/backend")

from app.browser.browser_controller import BrowserController

# Simple request handler serving local HTML
class SimpleHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"<html><head><title>Test Page</title></head><body><h1>Hello World</h1></body></html>")

    def log_message(self, format, *args):
        # Suppress server logging output
        pass

class TestBrowserController(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        # Bind to a random open port
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(('127.0.0.1', 0))
        cls.port = s.getsockname()[1]
        s.close()

        # Start simple thread-based local server
        cls.server = http.server.HTTPServer(('127.0.0.1', cls.port), SimpleHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.server_thread.start()

        cls.base_url = f"http://127.0.0.1:{cls.port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    async def asyncSetUp(self):
        # Initialize browser controller in headless mode for unit testing
        self.controller = BrowserController(headless=True)

    async def asyncTearDown(self):
        await self.controller.close()

    async def test_open_url_and_nav_actions(self):
        # Open local URL
        success = await self.controller.open_url(f"{self.base_url}/home")
        self.assertTrue(success)
        self.assertIsNotNone(self.controller.page)
        
        # Verify title
        title = await self.controller.page.title()
        self.assertEqual(title, "Test Page")

        # Tab actions
        success_new_tab = await self.controller.new_tab()
        self.assertTrue(success_new_tab)
        self.assertEqual(len(self.controller.context.pages), 2)

        # Close tab
        success_close = await self.controller.close_tab()
        self.assertTrue(success_close)
        self.assertEqual(len(self.controller.context.pages), 1)

    async def test_search_routing(self):
        # Mock open_url to verify URL construction without hitting the internet
        original_open_url = self.controller.open_url
        self.controller.open_url = AsyncMock(return_value=True)

        try:
            # Test Google search URL generation
            success = await self.controller.google_search("playwright python")
            self.assertTrue(success)
            self.controller.open_url.assert_called_with("https://www.google.com/search?q=playwright%20python")

            # Test YouTube search URL generation
            success_yt = await self.controller.youtube_search("lofi beats")
            self.assertTrue(success_yt)
            self.controller.open_url.assert_called_with("https://www.youtube.com/results?search_query=lofi%20beats")

            # Test GitHub search URL generation
            success_gh = await self.controller.github_search("antigravity")
            self.assertTrue(success_gh)
            self.controller.open_url.assert_called_with("https://github.com/search?q=antigravity")
        finally:
            self.controller.open_url = original_open_url

    async def test_nav_actions(self):
        # Navigate to page1
        await self.controller.open_url(f"{self.base_url}/page1")
        
        # Navigate to page2
        await self.controller.open_url(f"{self.base_url}/page2")
        
        # Test back
        self.assertTrue(await self.controller.back())
        self.assertEqual(self.controller.page.url, f"{self.base_url}/page1")
        
        # Test forward
        self.assertTrue(await self.controller.forward())
        self.assertEqual(self.controller.page.url, f"{self.base_url}/page2")
        
        # Test refresh
        self.assertTrue(await self.controller.refresh())
        self.assertEqual(self.controller.page.url, f"{self.base_url}/page2")

if __name__ == "__main__":
    unittest.main()
