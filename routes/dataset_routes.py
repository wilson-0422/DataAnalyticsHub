import os
import uuid
from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from models.dataset import DatasetCreate
from services.dataset_service import (
    get_all_datasets, get_dataset_by_id, create_dataset, delete_dataset,
    get_dataset_preview, import_csv_to_table, import_json_to_table
)
from middleware.auth import get_current_user, get_optional_user
from config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE

router = APIRouter()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@router.get("/", response_class=HTMLResponse)
async def list_datasets(request: Request, user: dict = Depends(get_optional_user)):
    datasets = get_all_datasets(user["id"] if user else None)
    return templates.TemplateResponse("datasets/list.html", {
        "request": request, "title": "数据集列表", "datasets": datasets, "user": user
    })


@router.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request, user: dict = Depends(get_optional_user)):
    return templates.TemplateResponse("datasets/upload.html", {
        "request": request, "title": "上传数据集", "user": user
    })


@router.post("/upload")
async def upload_dataset(
    request: Request,
    file: UploadFile = File(...),
    name: str = Form(...),
    description: str = Form(""),
    user: dict = Depends(get_optional_user)
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式: {ext}，仅支持 {', '.join(ALLOWED_EXTENSIONS)}")

    content = await file.read()
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过 10MB 限制")

    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f:
        f.write(content)

    user_id = user["id"] if user else None

    dataset = create_dataset(name, description, ext[1:], file_path, 0, 0, "[]", user_id)
    table_name = f"dataset_{dataset['id']}"

    try:
        if ext == ".csv":
            row_count, col_count, columns_info = import_csv_to_table(file_path, table_name)
        else:
            row_count, col_count, columns_info = import_json_to_table(file_path, table_name)

        from database import get_connection
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE datasets SET row_count = ?, column_count = ?, columns_info = ? WHERE id = ?",
            (row_count, col_count, columns_info, dataset["id"])
        )
        conn.commit()
        conn.close()

        return JSONResponse({"success": True, "dataset_id": dataset["id"], "message": "数据集上传成功"})
    except Exception as e:
        delete_dataset(dataset["id"])
        raise HTTPException(status_code=500, detail=f"数据导入失败: {str(e)}")


@router.get("/{dataset_id}", response_class=HTMLResponse)
async def dataset_detail(request: Request, dataset_id: int, user: dict = Depends(get_optional_user)):
    dataset = get_dataset_by_id(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="数据集不存在")

    preview = get_dataset_preview(dataset_id, limit=20)

    return templates.TemplateResponse("datasets/detail.html", {
        "request": request, "title": dataset["name"], "dataset": dataset,
        "preview": preview, "user": user
    })


@router.get("/api/{dataset_id}/preview")
async def api_dataset_preview(dataset_id: int, limit: int = 20):
    return get_dataset_preview(dataset_id, limit)


@router.delete("/api/{dataset_id}")
async def api_delete_dataset(dataset_id: int, user: dict = Depends(get_current_user)):
    dataset = get_dataset_by_id(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="数据集不存在")
    if dataset.get("user_id") and dataset["user_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="无权限删除此数据集")

    success = delete_dataset(dataset_id)
    return {"success": success}


@router.get("/api/list")
async def api_list_datasets(user: dict = Depends(get_optional_user)):
    datasets = get_all_datasets(user["id"] if user else None)
    return {"datasets": datasets}