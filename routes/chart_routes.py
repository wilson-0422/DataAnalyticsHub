import os
import json
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from models.chart import ChartCreate, ChartUpdate
from services.chart_service import (
    get_all_charts, get_chart_by_id, create_chart, update_chart, delete_chart
)
from services.dataset_service import get_all_datasets
from services.query_service import get_all_queries
from middleware.auth import get_current_user, get_optional_user

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@router.get("/", response_class=HTMLResponse)
async def list_charts(request: Request, user: dict = Depends(get_optional_user)):
    charts = get_all_charts(user["id"] if user else None)
    return templates.TemplateResponse("charts/list.html", {
        "request": request, "title": "图表列表", "charts": charts, "user": user
    })


@router.get("/create", response_class=HTMLResponse)
async def create_chart_page(request: Request, user: dict = Depends(get_optional_user)):
    datasets = get_all_datasets(user["id"] if user else None)
    queries = get_all_queries(user["id"] if user else None)
    return templates.TemplateResponse("charts/create.html", {
        "request": request, "title": "创建图表", "datasets": datasets,
        "queries": queries, "user": user
    })


@router.post("/api")
async def api_create_chart(chart: ChartCreate, user: dict = Depends(get_optional_user)):
    result = create_chart(
        chart.name, chart.description, chart.chart_type, chart.config_json,
        chart.dataset_id, chart.query_id, user["id"] if user else None, chart.is_public
    )
    return JSONResponse({"success": True, "chart": result})


@router.get("/{chart_id}", response_class=HTMLResponse)
async def view_chart(request: Request, chart_id: int, user: dict = Depends(get_optional_user)):
    chart = get_chart_by_id(chart_id)
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")

    return templates.TemplateResponse("charts/view.html", {
        "request": request, "title": chart["name"], "chart": chart, "user": user
    })


@router.put("/api/{chart_id}")
async def api_update_chart(chart_id: int, chart: ChartUpdate, user: dict = Depends(get_current_user)):
    existing = get_chart_by_id(chart_id)
    if not existing:
        raise HTTPException(status_code=404, detail="图表不存在")
    if existing.get("user_id") and existing["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限修改此图表")

    result = update_chart(
        chart_id, chart.name, chart.description, chart.config_json, chart.is_public
    )
    return JSONResponse({"success": True, "chart": result})


@router.delete("/api/{chart_id}")
async def api_delete_chart(chart_id: int, user: dict = Depends(get_current_user)):
    existing = get_chart_by_id(chart_id)
    if not existing:
        raise HTTPException(status_code=404, detail="图表不存在")
    if existing.get("user_id") and existing["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限删除此图表")

    success = delete_chart(chart_id)
    return {"success": success}


@router.get("/api/list")
async def api_list_charts(user: dict = Depends(get_optional_user)):
    charts = get_all_charts(user["id"] if user else None)
    return {"charts": charts}