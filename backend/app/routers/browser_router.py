"""
Aegis Browser Search Intent Router.
Routes text commands to BrowserController methods using a persistent background event loop thread.
"""

import asyncio
import threading
import re
import logging
from typing import Any
from app.browser.browser_controller import BrowserController

logger = logging.getLogger("AegisVoice")

# Setup a persistent background event loop for thread-safe async Playwright execution
_loop = None
_thread = None
_loop_lock = threading.Lock()

def get_background_loop() -> asyncio.AbstractEventLoop:
    """
    Returns or initializes the persistent background event loop running on a daemon thread.
    """
    global _loop, _thread
    with _loop_lock:
        if _loop is None:
            _loop = asyncio.new_event_loop()
            _thread = threading.Thread(target=_loop.run_forever, daemon=True)
            _thread.start()
            logger.info("Persistent background event loop thread started for browser automation.")
        return _loop

def run_async(coro) -> Any:
    """
    Schedules the coroutine on the background event loop and blocks for the result with a 30s timeout.
    """
    loop = get_background_loop()
    future = asyncio.run_coroutine_threadsafe(coro, loop)
    return future.result(timeout=30.0)

# Keep BrowserController singleton
controller = BrowserController()

def search(text: str) -> bool:
    """
    Parses user voice queries using regex and executes browser actions using BrowserController.
    Returns False for unmatched commands.
    """
    logger.info(f"Browser Router: evaluating command '{text}'")
    if not text:
        return False

    text_clean = text.strip()

    try:
        # 1. YouTube Search: "search youtube for <query>"
        m = re.search(r'\bsearch\s+youtube\s+for\s+(.+)$', text_clean, re.IGNORECASE)
        if m:
            query = m.group(1).strip()
            return run_async(controller.youtube_search(query))

        # 2. GitHub Search: "search github for <query>"
        m = re.search(r'\bsearch\s+github\s+for\s+(.+)$', text_clean, re.IGNORECASE)
        if m:
            query = m.group(1).strip()
            return run_async(controller.github_search(query))

        # 3. Generic Search: "search [for] <query>"
        m = re.search(r'\bsearch\s+(?:for\s+)?(.+)$', text_clean, re.IGNORECASE)
        if m:
            query = m.group(1).strip()
            return run_async(controller.google_search(query))

        # 4. Open YouTube: "open youtube"
        if re.search(r'\bopen\s+youtube\b', text_clean, re.IGNORECASE):
            return run_async(controller.open_url("https://www.youtube.com"))

        # 5. Open Google: "open google"
        if re.search(r'\bopen\s+google\b', text_clean, re.IGNORECASE):
            return run_async(controller.open_url("https://www.google.com"))

        # 6. Open GitHub: "open github"
        if re.search(r'\bopen\s+github\b', text_clean, re.IGNORECASE):
            return run_async(controller.open_url("https://www.github.com"))

        # 7. New tab: "new tab"
        if re.search(r'\bnew\s+tab\b', text_clean, re.IGNORECASE):
            return run_async(controller.new_tab())

        # 8. Close tab: "close tab"
        if re.search(r'\bclose\s+tab\b', text_clean, re.IGNORECASE):
            return run_async(controller.close_tab())

        # 9. Refresh: "refresh"
        if re.search(r'\brefresh\b', text_clean, re.IGNORECASE):
            return run_async(controller.refresh())

        # 10. Back: "back"
        if re.search(r'\bback\b', text_clean, re.IGNORECASE):
            return run_async(controller.back())

        # 11. Forward: "forward"
        if re.search(r'\bforward\b', text_clean, re.IGNORECASE):
            return run_async(controller.forward())

        # Unmatched commands return False
        logger.warning(f"Browser Router: command '{text}' did not match any routing rules.")
        return False

    except Exception as e:
        logger.error(f"Error executing browser routing command '{text}': {e}")
        return False

def shutdown() -> None:
    """
    Stops the background event loop cleanly and runs controller cleanup.
    """
    global _loop, _thread
    logger.info("Browser Router: shutting down browser controller and background loop...")
    with _loop_lock:
        if _loop is not None:
            # 1. Clean up browser controller resources first
            try:
                future = asyncio.run_coroutine_threadsafe(controller.close(), _loop)
                future.result(timeout=10.0)
            except Exception as e:
                logger.error(f"Error closing browser during shutdown: {e}")

            # 2. Stop the loop
            try:
                _loop.call_soon_threadsafe(_loop.stop)
            except Exception as e:
                logger.error(f"Error stopping loop: {e}")

            # 3. Wait for the thread to finish
            if _thread is not None:
                _thread.join(timeout=5.0)
                _thread = None

            _loop = None
            logger.info("Browser Router: background loop thread shut down cleanly.")
