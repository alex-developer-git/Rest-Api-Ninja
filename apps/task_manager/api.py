from apps.task_manager.models import Task
from ninja import Router
from .schemas import TaskCreateSchema, TaskOutSchema, TaskFilterSchema
from ninja_jwt.authentication import JWTAuth
from typing import List
from django.shortcuts import get_object_or_404

router = Router(auth=JWTAuth())


@router.post("/", response={201: TaskOutSchema, 400: dict})
def create_task(request, payload: TaskCreateSchema):
    """Create a task"""
    task = Task.objects.create(owner=request.user, **payload.dict())
    return 201, task


@router.get("/", response={200: List[TaskOutSchema], 404: dict})
def list_tasks(request):
    """Retrieve all tasks"""
    return 200, Task.objects.filter(owner=request.user).all()


@router.get("/{task_id}", response=TaskOutSchema)
def get_task(request, task_id: int):
    """Retrieve one task by id"""
    return get_object_or_404(Task, id=task_id, owner=request.user)


@router.put("/{task_id}", response=TaskOutSchema)
def update_task(request, task_id: int, payload: TaskCreateSchema):
    """Update one task by id"""
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    for attr, value in payload.dict(exclude_unset=True).items():
        if value is not None:
            setattr(task, attr, value)
    task.save()
    return task


@router.delete("/{task_id}")
def delete_task(request, task_id: int, ):
    """Delete a task by id"""
    task = get_object_or_404(Task, id=task_id, owner=request.user)
    task.delete()
    return {"success": True}


@router.get("/get-filter-list", response=List[TaskOutSchema])
def get_tasks(request, filters: TaskFilterSchema):
    """Retrieve list with tasks"""
    task = Task.objects.filter(owner=request.user)
    if filters.status:
        task = task.filter(status=filters.status)
    if filters.ordering:
        task = task.order_by(filters.ordering)
    return task
