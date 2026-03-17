from fastapi import Header, HTTPException

from app.core.config import settings


def require_api_token(x_api_token: str | None = Header(default=None)):
    expected = settings.API_TOKEN
    if not expected:
        return
    if x_api_token != expected:
        raise HTTPException(status_code=401, detail='Invalid API token')
