from fastapi import APIRouter, Request, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
import os

from models.user import UserCreate, UserLogin, TokenResponse
from services.user_service import (
    create_user, authenticate_user, create_access_token,
    get_user_by_username, get_user_by_id
)
from middleware.auth import get_current_user

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request, "title": "登录"})


@router.post("/login")
async def login(request: Request, credentials: UserLogin):
    user = authenticate_user(credentials.username, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_access_token(user["id"], user["username"])
    user_info = get_user_by_id(user["id"])

    response = JSONResponse({
        "access_token": token,
        "token_type": "bearer",
        "user": user_info
    })
    response.set_cookie(key="access_token", value=token, httponly=True, max_age=3600)
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request, "title": "注册"})


@router.post("/register")
async def register(user_data: UserCreate):
    existing = get_user_by_username(user_data.username)
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = create_user(user_data.username, user_data.email, user_data.password)
    token = create_access_token(user["id"], user["username"])
    user_info = get_user_by_id(user["id"])

    response = JSONResponse({
        "access_token": token,
        "token_type": "bearer",
        "user": user_info
    })
    response.set_cookie(key="access_token", value=token, httponly=True, max_age=3600)
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=302)
    response.delete_cookie("access_token")
    return response


@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="未登录")
    return {"user": user}