from ninja import Schema
from typing import Optional
from datetime import datetime


class TaskCreateSchema(Schema):
    title: str
    description: Optional[str] = None
    status: Optional[str] = None
    end_time: datetime


class TaskOutSchema(Schema):
    id: int
    title: str
    description: Optional[str] = None
    status: Optional[str] = None
    end_time: datetime
    created_at:datetime
    updated_at:datetime

class TaskFilterSchema(Schema):
    status: Optional[str] = None
    ordering: Optional[str] = None