from fastapi import HTTPException, status
from jose import JWTError, jwt

from app.core.config import settings
from app.utils.loggers import get_logger


logger = get_logger(__name__)


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        return payload

    except JWTError:
        logger.warning(
            "Invalid JWT token received"
        )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )