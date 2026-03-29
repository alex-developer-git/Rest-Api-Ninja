from typing import Optional
from ninja import Schema


class ServerCreateSchema(Schema):
    name: str
    ip_address: str
    status: Optional[str] = "online"


class ServerUpdateSchema(Schema):
    name: Optional[str] = None
    ip_address: Optional[str] = None
    status: Optional[str] = None


class ServerOutSchema(Schema):
    id: int
    owner_id: int
    name: str
    ip_address: str
    status: str
    created_at: str


class MetricCreateSchema(Schema):
    cpu_usage: float
    memory_usage: float
    load: float


class MetricOutSchema(Schema):
    id: int
    server_id: int
    cpu_usage: float
    memory_usage: float
    load: float
    created_at: str


class AlertOutSchema(Schema):
    id: int
    server_id: int
    message: str
    is_sent: bool
    created_at: str