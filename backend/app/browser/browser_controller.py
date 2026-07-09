"""
Aegis AI Playwright Browser Controller.
Manages browser launches, reusable tab sessions, and web actions like Google/YouTube/GitHub search.
"""

import time
import urllib.parse
import logging
from typing import Optional
from playwright.async_api import async_playwright

logger = logging.getLogger("AegisVoice")

class BrowserController:
    """
    Handles Playwright browser automation. Launches once, reuses the session, and reuses the active page.
    """

    def __init__(self, headless: bool = False):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.headless = headless

    async def _ensure_browser(self) -> None:
        """
        Validates the existing browser connection and page instance.
        Launches a new browser session if one doesn't exist.
        """
        # If browser exists but is disconnected, trigger clean-up
        if self.browser and not self.browser.is_connected():
            logger.warning("Browser connection lost. Re-launching browser session...")
            await self.close()

        if not self.browser:
            logger.info("Launching browser session...")
            try:
                self.playwright = await async_playwright().start()
                # Defaulting to Chromium
                self.browser = await self.playwright.chromium.launch(headless=self.headless)
                self.context = await self.browser.new_context()
                self.page = await self.context.new_page()
                logger.info("Browser started successfully.")
            except Exception as e:
                logger.error(f"Error launching browser: {e}")
                # Ensure half-initialized objects are cleared
                await self.close()
                raise e

        # Ensure active page is not closed
        if self.page and self.page.is_closed():
            logger.info("Active page tab was closed. Spawning a new page in the active context...")
            try:
                self.page = await self.context.new_page()
            except Exception as e:
                logger.error(f"Error restoring page tab: {e}")
                raise e

    async def open_url(self, url: str) -> bool:
        """
        Navigates the active page tab to the specified URL.
        """
        logger.info(f"Action: open_url -> '{url}'")
        try:
            await self._ensure_browser()
            await self.page.goto(url, wait_until="load")
            return True
        except Exception as e:
            logger.error(f"Failed to open URL '{url}': {e}")
            return False

    async def google_search(self, query: str) -> bool:
        """
        Performs a Google Search on the active page tab.
        """
        logger.info(f"Action: google_search -> '{query}'")
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        return await self.open_url(url)

    async def youtube_search(self, query: str) -> bool:
        """
        Performs a YouTube Search on the active page tab.
        """
        logger.info(f"Action: youtube_search -> '{query}'")
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.youtube.com/results?search_query={encoded_query}"
        return await self.open_url(url)

    async def github_search(self, query: str) -> bool:
        """
        Performs a GitHub Search on the active page tab.
        """
        logger.info(f"Action: github_search -> '{query}'")
        encoded_query = urllib.parse.quote(query)
        url = f"https://github.com/search?q={encoded_query}"
        return await self.open_url(url)

    async def new_tab(self) -> bool:
        """
        Creates a new page tab in the active context and switches to it.
        """
        logger.info("Action: new_tab")
        try:
            await self._ensure_browser()
            self.page = await self.context.new_page()
            return True
        except Exception as e:
            logger.error(f"Failed to open new tab: {e}")
            return False

    async def close_tab(self) -> bool:
        """
        Closes the active page tab and switches focus to the previous open tab.
        """
        logger.info("Action: close_tab")
        try:
            await self._ensure_browser()
            if self.page:
                await self.page.close()
            
            # Re-evaluate remaining pages in context
            pages = self.context.pages
            if pages:
                self.page = pages[-1]
                logger.info("Switched focus to the previous active tab.")
            else:
                self.page = await self.context.new_page()
                logger.info("No tabs left. Created an empty default tab.")
            return True
        except Exception as e:
            logger.error(f"Failed to close tab: {e}")
            return False

    async def back(self) -> bool:
        """
        Navigates back in the active tab's history.
        """
        logger.info("Action: back")
        try:
            await self._ensure_browser()
            await self.page.go_back()
            return True
        except Exception as e:
            logger.error(f"Failed to navigate back: {e}")
            return False

    async def forward(self) -> bool:
        """
        Navigates forward in the active tab's history.
        """
        logger.info("Action: forward")
        try:
            await self._ensure_browser()
            await self.page.go_forward()
            return True
        except Exception as e:
            logger.error(f"Failed to navigate forward: {e}")
            return False

    async def refresh(self) -> bool:
        """
        Reloads the current page in the active tab.
        """
        logger.info("Action: refresh")
        try:
            await self._ensure_browser()
            await self.page.reload()
            return True
        except Exception as e:
            logger.error(f"Failed to refresh: {e}")
            return False

    async def close(self) -> None:
        """
        Closes the active page, browser, and stops Playwright.
        """
        logger.info("Action: close (shutting down browser)")
        try:
            if self.page:
                try:
                    await self.page.close()
                except Exception:
                    pass
                self.page = None

            if self.browser:
                try:
                    await self.browser.close()
                except Exception:
                    pass
                self.browser = None

            if self.playwright:
                try:
                    await self.playwright.stop()
                except Exception:
                    pass
                self.playwright = None
        except Exception as e:
            logger.error(f"Error cleaning up browser: {e}")
