from fastapi import Request, HTTPException, status, WebSocket
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional
import os

JWT_SECRET = os.getenv("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"

security = HTTPBearer()

async def verify_jwt_token(credentials: HTTPAuthorizationCredentials) -> dict:
    """Verify JWT token and return payload"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def verify_websocket_token(token: str) -> dict:
    """Verify JWT token for WebSocket connections and return payload"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise ValueError("Invalid token: missing user_id")
        return {"user_id": user_id, "email": payload.get("email")}
    except JWTError as e:
        raise ValueError(f"Invalid token: {str(e)}")

async def get_current_user(credentials: HTTPAuthorizationCredentials = security) -> dict:
    """Get current user from JWT token"""
    payload = await verify_jwt_token(credentials)
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return {"user_id": user_id, "email": payload.get("email")}
