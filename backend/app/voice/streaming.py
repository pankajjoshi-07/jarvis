"""
Aegis AI WebSocket Audio Streaming Service.
Broadcasts microphone bytes arrays to transcription models.
"""

from typing import AsyncGenerator


class AudioStreamingService:
    """
    WebSocket client streaming data buffer.
    """

    async def stream_microphone_input(self) -> AsyncGenerator[bytes, None]:
        """
        Yields audio buffer chunks as they arrive from client sockets.
        """
        # Stub streaming
        yield b""
