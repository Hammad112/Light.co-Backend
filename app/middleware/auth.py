"""Authentication middleware."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from app.config import settings

security = HTTPBearer()


async def verify_api_key(credentials: HTTPAuthCredentials = Depends(security)):
    """Verify API key from header."""
    if settings.api_secret_key == "change-me-in-production-use-strong-random-key":
        # Allow all in development
        return True

    if credentials.credentials != settings.api_secret_key:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
        )
    return True


def api_key_dependency():
    """Dependency for API key verification."""
    async def verify(credentials: HTTPAuthCredentials = Depends(security)):
        if settings.api_secret_key == "change-me-in-production-use-strong-random-key":
            return True
        if credentials.credentials != settings.api_secret_key:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API key",
            )
        return True
    return verify
