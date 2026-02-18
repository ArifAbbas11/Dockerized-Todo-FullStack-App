"""
WebSocket API Endpoint

Handles WebSocket connections for real-time updates.
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends, HTTPException
from uuid import UUID
from typing import Optional

from ..services.connection_manager import get_connection_manager
from ..middleware.auth import verify_websocket_token

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(..., description="JWT authentication token")
):
    """
    WebSocket endpoint for real-time task updates.

    Usage:
    ```javascript
    const ws = new WebSocket(`ws://localhost:8005/ws?token=${authToken}`);

    ws.onmessage = (event) => {
        const message = JSON.parse(event.data);
        console.log('Received:', message);
    };
    ```

    Message format:
    ```json
    {
        "type": "task_event",
        "event_type": "task.created",
        "event_id": "uuid",
        "timestamp": "ISO 8601",
        "data": { ... }
    }
    ```
    """
    connection_manager = get_connection_manager()
    user_id = None

    try:
        # Verify token and extract user_id
        user_data = await verify_websocket_token(token)
        user_id = UUID(user_data["user_id"])

        # Accept connection
        await connection_manager.connect(websocket, user_id)

        # Send welcome message
        await websocket.send_json({
            "type": "connected",
            "message": "WebSocket connection established",
            "user_id": str(user_id)
        })

        # Keep connection alive and handle incoming messages
        while True:
            # Receive messages (for ping/pong or client commands)
            data = await websocket.receive_text()

            # Handle ping
            if data == "ping":
                await websocket.send_json({"type": "pong"})

            # Handle other client messages if needed
            logger.debug(f"Received from client: {data}", extra={"user_id": str(user_id)})

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
        if user_id:
            connection_manager.disconnect(websocket, user_id)

    except Exception as e:
        logger.error(
            f"WebSocket error: {str(e)}",
            extra={
                "user_id": str(user_id) if user_id else None,
                "error": str(e)
            },
            exc_info=True
        )
        if user_id:
            connection_manager.disconnect(websocket, user_id)


@router.get("/connections/count")
async def get_connection_count():
    """
    Get total number of active WebSocket connections.

    For monitoring and debugging.
    """
    connection_manager = get_connection_manager()
    return {
        "total_connections": connection_manager.get_connection_count()
    }
