from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ChartCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    chart_type: str
    config_json: str
    dataset_id: Optional[int] = None
    query_id: Optional[int] = None
    is_public: bool = False


class ChartUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    config_json: Optional[str] = None
    is_public: Optional[bool] = None


class ChartResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    chart_type: str
    config_json: str
    dataset_id: Optional[int] = None
    query_id: Optional[int] = None
    user_id: Optional[int] = None
    is_public: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None