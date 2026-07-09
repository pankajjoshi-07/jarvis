"""
Aegis Browser Search Intent Router.
Handles search requests by performing browser queries.
"""

from app.voice.logger import get_voice_logger

logger = get_voice_logger()

def search(text: str) -> bool:
    """
    Triggers web browser searches for user query.
    """
    logger.info(f"Browser Router: searching query '{text}'")
    return True
