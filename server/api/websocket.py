"""server.api.websocket

WebSocket support for real-time dashboard updates.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List, Set
import logging
import json
import asyncio

router = APIRouter()
logger = logging.getLogger(__name__)

# Store active WebSocket connections
active_connections: Set[WebSocket] = set()


class ConnectionManager:
    """Manages WebSocket connections"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and store new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error sending to WebSocket: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)


manager = ConnectionManager()


@router.websocket("/updates")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    Sends alerts, statistics, and system status to dashboard
    """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and listen for messages
            data = await websocket.receive_text()
            logger.debug(f"Received WebSocket message: {data}")
            
            # Echo back (or handle specific commands)
            await websocket.send_json({
                "type": "ack",
                "message": "Message received"
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


async def send_alert_notification(alert: dict):
    """
    Send alert notification to all connected dashboard clients
    """
    message = {
        "type": "alert",
        "data": alert
    }
    await manager.broadcast(message)


async def send_statistics_update(stats: dict):
    """
    Send statistics update to all connected dashboard clients
    """
    message = {
        "type": "statistics",
        "data": stats
    }
    await manager.broadcast(message)


async def send_system_status(status: dict):
    """
    Send system status update to all connected dashboard clients
    """
    message = {
        "type": "status",
        "data": status
    }
    await manager.broadcast(message)
