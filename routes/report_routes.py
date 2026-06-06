import os
import json
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from models.report import ReportCreate, ReportUpdate
from services.report_service import (
    get_all_reports, get_report_by_id, create_report, update_report, delete_report
)
from services.chart_service import get_all_charts
from middleware.auth import get_current_user, get_optional_user

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@router.get("/", response_class=HTMLResponse)
async def list_reports(request: Request, user: dict = Depends(get_optional_user)):
    reports = get_all_reports(user["id"] if user else None)
    return templates.TemplateResponse("reports/list.html", {
        "request": request, "title": "报表列表", "reports": reports, "user": user
    })


@router.get("/create", response_class=HTMLResponse)
async def create_report_page(request: Request, user: dict = Depends(get_optional_user)):
    charts = get_all_charts(user["id"] if user else None)
    return templates.TemplateResponse("reports/create.html", {
        "request": request, "title": "创建报表", "charts": charts, "user": user
    })


@router.post("/api")
async def api_create_report(report: ReportCreate, user: dict = Depends(get_optional_user)):
    result = create_report(
        report.title, report.description, report.content_json,
        report.chart_ids, user["id"] if user else None, report.is_public
    )
    return JSONResponse({"success": True, "report": result})


@router.get("/{report_id}", response_class=HTMLResponse)
async def view_report(request: Request, report_id: int, user: dict = Depends(get_optional_user)):
    report = get_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报表不存在")

    return templates.TemplateResponse("reports/view.html", {
        "request": request, "title": report["title"], "report": report, "user": user
    })


@router.put("/api/{report_id}")
async def api_update_report(report_id: int, report: ReportUpdate, user: dict = Depends(get_current_user)):
    existing = get_report_by_id(report_id)
    if not existing:
        raise HTTPException(status_code=404, detail="报表不存在")
    if existing.get("user_id") and existing["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限修改此报表")

    result = update_report(
        report_id, report.title, report.description, report.content_json,
        report.chart_ids, report.is_public
    )
    return JSONResponse({"success": True, "report": result})


@router.delete("/api/{report_id}")
async def api_delete_report(report_id: int, user: dict = Depends(get_current_user)):
    existing = get_report_by_id(report_id)
    if not existing:
        raise HTTPException(status_code=404, detail="报表不存在")
    if existing.get("user_id") and existing["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限删除此报表")

    success = delete_report(report_id)
    return {"success": success}


@router.get("/api/list")
async def api_list_reports(user: dict = Depends(get_optional_user)):
    reports = get_all_reports(user["id"] if user else None)
    return {"reports": reports}