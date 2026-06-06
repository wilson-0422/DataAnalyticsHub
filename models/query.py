from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class QueryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    sql_text: str
    dataset_id: Optional[int] = None
    is_public: bool = False


class QueryExecute(BaseModel):
    sql_text: str
    dataset_id: Optional[int] = None


class QueryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    sql_text: str
    dataset_id: Optional[int] = None
    user_id: Optional[int] = None
    is_public: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class QueryHistoryResponse(BaseModel):
    id: int
    sql_text: str
    dataset_id: Optional[int] = None
    user_id: Optional[int] = None
    execution_time_ms: Optional[float] = None
    row_count: int = 0
    status: str = "success"
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None