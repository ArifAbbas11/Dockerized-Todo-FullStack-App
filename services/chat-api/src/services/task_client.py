"""
Dapr Service Invocation Client for Task Service

Provides methods to call task-service endpoints via Dapr service invocation.
Enables service-to-service communication without hardcoded URLs.
"""

import os
import logging
from typing import Dict, List, Optional, Any
from uuid import UUID
import requests

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = os.getenv("DAPR_HTTP_PORT", "3500")
TASK_SERVICE_APP_ID = os.getenv("TASK_SERVICE_APP_ID", "task-service")


class TaskServiceClient:
    """
    Client for calling task-service via Dapr service invocation.

    Features:
    - Service discovery via Dapr (no hardcoded URLs)
    - Automatic retry and circuit breaking (via Dapr)
    - mTLS encryption (via Dapr)
    - Distributed tracing (via Dapr)

    Usage:
        client = TaskServiceClient()
        tasks = await client.get_user_tasks(user_id)
    """

    def __init__(self):
        self.dapr_url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/invoke/{TASK_SERVICE_APP_ID}/method"

    def _make_request(
        self,
        method: str,
        endpoint: str,
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> Optional[Dict]:
        """
        Make HTTP request via Dapr service invocation.

        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: Service endpoint path (e.g., "/tasks")
            headers: Optional HTTP headers
            json_data: Optional JSON body
            params: Optional query parameters

        Returns:
            Response JSON or None on error
        """
        try:
            url = f"{self.dapr_url}{endpoint}"

            # Add default headers
            request_headers = headers or {}
            if "Content-Type" not in request_headers:
                request_headers["Content-Type"] = "application/json"

            response = requests.request(
                method=method,
                url=url,
                headers=request_headers,
                json=json_data,
                params=params,
                timeout=10
            )

            if response.status_code in [200, 201]:
                return response.json()
            elif response.status_code == 204:
                return {}
            else:
                logger.error(
                    f"Task service request failed: {response.status_code}",
                    extra={
                        "method": method,
                        "endpoint": endpoint,
                        "status_code": response.status_code,
                        "response": response.text
                    }
                )
                return None

        except requests.exceptions.RequestException as e:
            logger.error(
                f"Error calling task service via Dapr: {str(e)}",
                extra={
                    "method": method,
                    "endpoint": endpoint,
                    "error": str(e)
                }
            )
            return None

    def get_user_tasks(
        self,
        user_id: UUID,
        auth_token: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> Optional[List[Dict]]:
        """
        Get all tasks for a user.

        Args:
            user_id: User ID
            auth_token: JWT authentication token
            filters: Optional filters (priority, category, tags, etc.)

        Returns:
            List of task dictionaries or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}
        params = filters or {}

        response = self._make_request(
            method="GET",
            endpoint=f"/users/{user_id}/tasks",
            headers=headers,
            params=params
        )

        if response is not None:
            logger.info(
                f"Retrieved tasks for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_count": len(response.get("tasks", []))
                }
            )

        return response.get("tasks") if response else None

    def get_task_by_id(
        self,
        user_id: UUID,
        task_id: UUID,
        auth_token: str
    ) -> Optional[Dict]:
        """
        Get a specific task by ID.

        Args:
            user_id: User ID
            task_id: Task ID
            auth_token: JWT authentication token

        Returns:
            Task dictionary or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}

        response = self._make_request(
            method="GET",
            endpoint=f"/users/{user_id}/tasks/{task_id}",
            headers=headers
        )

        if response is not None:
            logger.info(
                f"Retrieved task {task_id} for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_id": str(task_id)
                }
            )

        return response

    def create_task(
        self,
        user_id: UUID,
        auth_token: str,
        task_data: Dict[str, Any]
    ) -> Optional[Dict]:
        """
        Create a new task.

        Args:
            user_id: User ID
            auth_token: JWT authentication token
            task_data: Task data (title, description, due_date, etc.)

        Returns:
            Created task dictionary or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}

        response = self._make_request(
            method="POST",
            endpoint=f"/users/{user_id}/tasks",
            headers=headers,
            json_data=task_data
        )

        if response is not None:
            logger.info(
                f"Created task for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_id": response.get("id")
                }
            )

        return response

    def update_task(
        self,
        user_id: UUID,
        task_id: UUID,
        auth_token: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict]:
        """
        Update an existing task.

        Args:
            user_id: User ID
            task_id: Task ID
            auth_token: JWT authentication token
            updates: Fields to update

        Returns:
            Updated task dictionary or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}

        response = self._make_request(
            method="PUT",
            endpoint=f"/users/{user_id}/tasks/{task_id}",
            headers=headers,
            json_data=updates
        )

        if response is not None:
            logger.info(
                f"Updated task {task_id} for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_id": str(task_id),
                    "updated_fields": list(updates.keys())
                }
            )

        return response

    def complete_task(
        self,
        user_id: UUID,
        task_id: UUID,
        auth_token: str
    ) -> Optional[Dict]:
        """
        Mark a task as completed.

        Args:
            user_id: User ID
            task_id: Task ID
            auth_token: JWT authentication token

        Returns:
            Updated task dictionary or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}

        response = self._make_request(
            method="POST",
            endpoint=f"/users/{user_id}/tasks/{task_id}/complete",
            headers=headers
        )

        if response is not None:
            logger.info(
                f"Completed task {task_id} for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_id": str(task_id)
                }
            )

        return response

    def delete_task(
        self,
        user_id: UUID,
        task_id: UUID,
        auth_token: str
    ) -> bool:
        """
        Delete a task.

        Args:
            user_id: User ID
            task_id: Task ID
            auth_token: JWT authentication token

        Returns:
            True if successful, False otherwise
        """
        headers = {"Authorization": f"Bearer {auth_token}"}

        response = self._make_request(
            method="DELETE",
            endpoint=f"/users/{user_id}/tasks/{task_id}",
            headers=headers
        )

        if response is not None:
            logger.info(
                f"Deleted task {task_id} for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "task_id": str(task_id)
                }
            )
            return True

        return False

    def search_tasks(
        self,
        user_id: UUID,
        auth_token: str,
        query: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> Optional[List[Dict]]:
        """
        Search tasks by query string.

        Args:
            user_id: User ID
            auth_token: JWT authentication token
            query: Search query
            filters: Optional additional filters

        Returns:
            List of matching task dictionaries or None on error
        """
        headers = {"Authorization": f"Bearer {auth_token}"}
        params = {"q": query}
        if filters:
            params.update(filters)

        response = self._make_request(
            method="GET",
            endpoint=f"/users/{user_id}/tasks/search",
            headers=headers,
            params=params
        )

        if response is not None:
            logger.info(
                f"Searched tasks for user {user_id}",
                extra={
                    "user_id": str(user_id),
                    "query": query,
                    "result_count": len(response.get("tasks", []))
                }
            )

        return response.get("tasks") if response else None


# Singleton instance
_task_client = None


def get_task_client() -> TaskServiceClient:
    """Get or create the task service client singleton"""
    global _task_client
    if _task_client is None:
        _task_client = TaskServiceClient()
    return _task_client
