import os
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from models.query import QueryCreate, QueryExecute
from services.query_service import (
    execute_sql, get_all_queries, get_query_by_id, create_query,
    delete_query, get_query_history, get_table_schema
)
from services.dataset_service import get_all_datasets
from middleware.auth import get_current_user, get_optional_user

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@router.get("/", response_class=HTMLResponse)
async def list_queries(request: Request, user: dict = Depends(get_optional_user)):
    queries = get_all_queries(user["id"] if user else None)
    return templates.TemplateResponse("queries/builder.html", {
        "request": request, "title": "SQL 查询", "queries": queries, "user": user
    })


@router.get("/builder", response_class=HTMLResponse)
async def query_builder(request: Request, user: dict = Depends(get_optional_user)):
    datasets = get_all_datasets(user["id"] if user else None)
    queries = get_all_queries(user["id"] if user else None)
    return templates.TemplateResponse("queries/builder.html", {
        "request": request, "title": "SQL 查询构建器", "datasets": datasets,
        "queries": queries, "user": user
    })


@router.post("/execute")
async def execute_query(query: QueryExecute, user: dict = Depends(get_optional_user)):
    result = execute_sql(
        query.sql_text,
        user_id=user["id"] if user else None,
        dataset_id=query.dataset_id
    )
    return JSONResponse(result)


@router.post("/save")
async def save_query(query: QueryCreate, user: dict = Depends(get_optional_user)):
    if not user:
        raise HTTPException(status_code=401, detail="请先登录")

    result = create_query(
        query.name, query.description, query.sql_text,
        query.dataset_id, user["id"], query.is_public
    )
    return JSONResponse({"success": True, "query": result})


@router.get("/{query_id}", response_class=HTMLResponse)
async def query_detail(request: Request, query_id: int, user: dict = Depends(get_optional_user)):
    query = get_query_by_id(query_id)
    if not query:
        raise HTTPException(status_code=404, detail="查询不存在")

    result = execute_sql(query["sql_text"], user_id=user["id"] if user else None,
                         dataset_id=query.get("dataset_id"))

    return templates.TemplateResponse("queries/results.html", {
        "request": request, "title": query["name"], "query": query,
        "result": result, "user": user
    })


@router.delete("/api/{query_id}")
async def api_delete_query(query_id: int, user: dict = Depends(get_current_user)):
    query = get_query_by_id(query_id)
    if not query:
        raise HTTPException(status_code=404, detail="查询不存在")
    if query.get("user_id") and query["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限删除此查询")

    success = delete_query(query_id)
    return {"success": success}


@router.get("/api/history")
async def api_query_history(user: dict = Depends(get_optional_user)):
    history = get_query_history(user["id"] if user else None)
    return {"history": history}


@router.get("/api/schema/{dataset_id}")
async def api_dataset_schema(dataset_id: int):
    return get_table_schema(dataset_id)