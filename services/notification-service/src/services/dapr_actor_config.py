"""
Dapr Actor Configuration for Reminder Scheduling

Configures actor hosting to enable Dapr Actor Reminders.
"""

from fastapi import FastAPI
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


def configure_dapr_actors(app: FastAPI):
    """
    Configure Dapr actor endpoints for the notification service.

    This enables actor hosting so we can use Dapr Actor Reminders.
    """

    @app.get("/dapr/config")
    async def dapr_config():
        """
        Dapr actor configuration endpoint.

        Returns the actor configuration for this service.
        """
        config = {
            "entities": ["ReminderActor"],
            "actorIdleTimeout": "1h",
            "actorScanInterval": "30s",
            "drainOngoingCallTimeout": "30s",
            "drainRebalancedActors": True
        }

        logger.info("Dapr actor configuration requested", extra={"config": config})
        return config

    @app.post("/actors/ReminderActor/{actor_id}/method/remind")
    async def actor_reminder_method(actor_id: str, request_data: Dict[str, Any]):
        """
        Dapr Actor method endpoint for reminder callbacks.

        This is called by Dapr when an actor reminder fires.

        Args:
            actor_id: Actor ID (reminder ID)
            request_data: Request data containing reminder information
        """
        try:
            logger.info(
                f"Actor reminder method called for actor {actor_id}",
                extra={"actor_id": actor_id, "request_data": request_data}
            )

            # Extract reminder ID from actor ID or request data
            reminder_id = actor_id

            # Trigger reminder delivery
            import httpx

            delivery_url = f"http://localhost:8004/delivery/reminder/{reminder_id}"

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(delivery_url)

                if response.status_code == 200:
                    logger.info(
                        f"Reminder {reminder_id} delivered successfully",
                        extra={"reminder_id": reminder_id}
                    )
                    return {"status": "success"}
                else:
                    logger.error(
                        f"Failed to deliver reminder {reminder_id}: {response.status_code}",
                        extra={
                            "reminder_id": reminder_id,
                            "status_code": response.status_code
                        }
                    )
                    return {"status": "error", "message": f"Delivery failed: {response.status_code}"}

        except Exception as e:
            logger.error(
                f"Error in actor reminder method: {str(e)}",
                extra={"actor_id": actor_id, "error": str(e)},
                exc_info=True
            )
            return {"status": "error", "message": str(e)}

    @app.delete("/actors/ReminderActor/{actor_id}")
    async def deactivate_actor(actor_id: str):
        """
        Dapr actor deactivation endpoint.

        Called by Dapr when an actor is being deactivated.
        """
        logger.info(f"Actor {actor_id} deactivated", extra={"actor_id": actor_id})
        return {"status": "success"}

    logger.info("Dapr actor endpoints configured")
