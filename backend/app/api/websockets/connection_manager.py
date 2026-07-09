"""
Aegis AI WebSocket Connections Manager.
Controls active channels, tracks clients status, and broadcasts real-time streams.
"""

from typing import List, Dict, Any
from fastapi import WebSocket


class ConnectionManager:
    """
    WebSocket client manager.
    Tracks active client connections, handles heartbeats, and handles messaging broadcasts.
    """

    def __init__(self) -> None:
        """Initializes empty active connections list."""
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        """
        Accepts incoming socket request and registers client.
        """
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """
        Removes client from active array lists.
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket) -> None:
        """
        Sends private payload to specific client socket.
        """
        await websocket.send_json(message)

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """
        Sends payload to all connected sockets.
        """
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                # Handle disconnected socket during broadcast
                pass


# Global singleton connection manager
ws_manager = ConnectionManager()
