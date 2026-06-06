from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ReportCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    content_json: Optional[str] = None
    chart_ids: list[int] = []
    is_public: bool = False


class ReportUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content_json: Optional[str] = None
    chart_ids: Optional[list[int]] = None
    is_public: Optional[bool] = None


class ReportResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    content_json: Optional[str] = None
    user_id: Optional[int] = None
    is_public: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    charts: list = []