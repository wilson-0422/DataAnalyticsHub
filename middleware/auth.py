from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse
from typing import Optional

from services.user_service import decode_access_token, get_user_by_id


async def get_current_user(request: Request) -> Optional[dict]:
    token = request.cookies.get("access_token")
    if not token:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")

    if not token:
        return None

    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    user = get_user_by_id(int(user_id))
    return user


async def require_auth(request: Request) -> dict:
    user = await get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user


async def get_optional_user(request: Request) -> Optional[dict]:
    return await get_current_user(request)