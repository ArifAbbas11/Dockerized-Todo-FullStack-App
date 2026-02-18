"""
User Service Client

Client for interacting with the user service API to fetch user information.
This replaces direct database queries for better service isolation.
"""

import logging
import os
from typing import Optional
from uuid import UUID
import httpx

logger = logging.getLogger(__name__)


class UserServiceClient:
    """Client for user service API"""

    def __init__(self):
        self.user_service_url = os.getenv(
            "USER_SERVICE_URL",
            "http://localhost:8003"
        )
        self.timeout = 10.0

    async def get_user_email(self, user_id: UUID) -> Optional[str]:
        """
        Get user email from user service API.

        Args:
            user_id: User ID

        Returns:
            User email if found, None otherwise
        """
        try:
            url = f"{self.user_service_url}/users/{user_id}"

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url)

                if response.status_code == 200:
                    user_data = response.json()
                    email = user_data.get("email")

                    if email:
                        logger.info(
                            f"Retrieved email for user {user_id}",
                            extra={"user_id": str(user_id)}
                        )
                        return email
                    else:
                        logger.warning(
                            f"User {user_id} data missing email field",
                            extra={"user_id": str(user_id)}
                        )
                        return None

                elif response.status_code == 404:
                    logger.warning(
                        f"User {user_id} not found in user service",
                        extra={"user_id": str(user_id)}
                    )
                    return None

                else:
                    logger.error(
                        f"Error fetching user {user_id}: {response.status_code}",
                        extra={
                            "user_id": str(user_id),
                            "status_code": response.status_code
                        }
                    )
                    return None

        except httpx.TimeoutException:
            logger.error(
                f"Timeout fetching user {user_id} from user service",
                extra={"user_id": str(user_id)}
            )
            return None

        except Exception as e:
            logger.error(
                f"Error fetching user {user_id}: {str(e)}",
                extra={"user_id": str(user_id), "error": str(e)},
                exc_info=True
            )
            return None

    async def get_user_email_with_fallback(
        self,
        user_id: UUID,
        session
    ) -> Optional[str]:
        """
        Get user email with fallback to database query.

        This method tries the user service API first, and falls back
        to direct database query if the API is unavailable.

        Args:
            user_id: User ID
            session: Database session for fallback

        Returns:
            User email if found, None otherwise
        """
        # Try user service API first
        email = await self.get_user_email(user_id)

        if email:
            return email

        # Fallback to database query
        logger.info(
            f"Falling back to database query for user {user_id}",
            extra={"user_id": str(user_id)}
        )

        try:
            from sqlalchemy import text

            result = session.execute(
                text("SELECT email FROM users WHERE id = :user_id"),
                {"user_id": str(user_id)}
            )
            row = result.fetchone()

            if row:
                email = row[0]
                logger.info(
                    f"Retrieved email for user {user_id} from database",
                    extra={"user_id": str(user_id)}
                )
                return email

            logger.warning(
                f"User {user_id} not found in database",
                extra={"user_id": str(user_id)}
            )
            return None

        except Exception as e:
            logger.error(
                f"Error fetching user email from database: {str(e)}",
                extra={"user_id": str(user_id), "error": str(e)},
                exc_info=True
            )
            return None


# Global user service client instance
_user_service_client: Optional[UserServiceClient] = None


def get_user_service_client() -> UserServiceClient:
    """Get or create user service client instance"""
    global _user_service_client
    if _user_service_client is None:
        _user_service_client = UserServiceClient()
    return _user_service_client
