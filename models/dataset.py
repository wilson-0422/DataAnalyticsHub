from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DatasetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    source_type: str


class DatasetResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    source_type: str
    file_path: Optional[str] = None
    row_count: int = 0
    column_count: int = 0
    columns_info: Optional[str] = None
    user_id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None