from django.shortcuts import get_object_or_404
from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .models import Server, ServerMetric, Alert
from .schemas import (ServerCreateSchema, ServerUpdateSchema, ServerOutSchema, MetricCreateSchema,
                      MetricOutSchema, AlertOutSchema, )

router = Router(auth=JWTAuth())


def serialize_server(server: Server) -> dict:
    """
    Convert a Server instance into a serializable dictionary.
    """
    return {"id": server.id, "owner_id": server.owner_id, "name": server.name, "ip_address": server.ip_address,
            "status": server.status, "created_at": server.created_at.isoformat(), }


def serialize_metric(metric: ServerMetric) -> dict:
    """
    Convert a ServerMetric instance into a serializable dictionary.
    """
    return {"id": metric.id, "server_id": metric.server_id, "cpu_usage": metric.cpu_usage,
            "memory_usage": metric.memory_usage, "load": metric.load, "created_at": metric.created_at.isoformat(), }


def serialize_alert(alert: Alert) -> dict:
    """
    Convert an Alert instance into a serializable dictionary.
    """
    return {"id": alert.id, "server_id": alert.server_id, "message": alert.message, "is_sent": alert.is_sent,
            "created_at": alert.created_at.isoformat(), }


@router.post("/servers", response=ServerOutSchema)
def create_server(request, payload: ServerCreateSchema) -> dict:
    """
    Create a new server for the authenticated user.
    """
    server = Server.objects.create(owner=request.user, name=payload.name, ip_address=payload.ip_address,
                                   status=payload.status, )
    return serialize_server(server)


@router.get("/servers", response=list[ServerOutSchema])
def list_servers(request) -> list[dict]:
    """
    Retrieve all servers of the authenticated user.
    """
    servers = Server.objects.filter(owner=request.user)
    return [serialize_server(server) for server in servers]


@router.get("/servers/{server_id}", response=ServerOutSchema)
def get_server(request, server_id: int) -> dict:
    """
    Retrieve a single server by its ID.
    """
    server = get_object_or_404(Server, id=server_id, owner=request.user)
    return serialize_server(server)


@router.put("/servers/{server_id}", response={200: ServerOutSchema, 403: dict})
def update_server(request, server_id: int, payload: ServerUpdateSchema):
    """
    Update a server if the current user is the owner.
    """
    server = get_object_or_404(Server, id=server_id)
    if server.owner != request.user:
        return 403, {"message": "You cannot edit this server"}
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(server, attr, value)
    server.save()
    return 200, serialize_server(server)


@router.delete("/servers/{server_id}", response={200: dict, 403: dict})
def delete_server(request, server_id: int):
    """
    Delete a server if the current user is the owner.
    """
    server = get_object_or_404(Server, id=server_id)
    if server.owner != request.user:
        return 403, {"message": "You cannot delete this server"}
    server.delete()
    return 200, {"success": True}


@router.post("/servers/{server_id}/metrics", response=MetricOutSchema)
def add_metric(request, server_id: int, payload: MetricCreateSchema) -> dict:
    """
    Add metrics for a specific server.
    """
    server = get_object_or_404(Server, id=server_id, owner=request.user)
    metric = ServerMetric.objects.create(server=server, cpu_usage=payload.cpu_usage,
                                         memory_usage=payload.memory_usage, load=payload.load, )
    if payload.cpu_usage >= 100 or payload.memory_usage >= 100 or payload.load >= 10:
        Alert.objects.create(server=server, message="Critical metric value reached", is_sent=True, )
    return serialize_metric(metric)


@router.get("/servers/{server_id}/metrics", response=list[MetricOutSchema])
def list_metrics(request, server_id: int) -> list[dict]:
    """
    Retrieve all metrics for a specific server.
    """
    server = get_object_or_404(Server, id=server_id, owner=request.user)
    metrics = server.metrics.all()
    return [serialize_metric(metric) for metric in metrics]


@router.get("/servers/{server_id}/alerts", response=list[AlertOutSchema])
def list_alerts(request, server_id: int) -> list[dict]:
    """
    Retrieve all alerts for a specific server.
    """
    server = get_object_or_404(Server, id=server_id, owner=request.user)
    alerts = server.alerts.all()
    return [serialize_alert(alert) for alert in alerts]
