from fastapi import APIRouter, HTTPException, Depends, status, Query
from typing import List, Optional
import schemas
from crud import TaskRepository
from database import database

router = APIRouter(prefix="/tasks", tags=["tasks"])

def get_repository():
    return TaskRepository(database)

@router.get("/", response_model=List[schemas.TaskResponse])
async def get_tasks(
    completed: Optional[bool] = Query(None, description="Фильтр по статусу"),
    skip: int = Query(0, description="Сколько пропустить", ge=0),
    limit: int = Query(10, description="Сколько вернуть", ge=1, le=100),
    repo: TaskRepository = Depends(get_repository)
):
    tasks = await repo.get_all(completed=completed, skip=skip, limit=limit)
    result = []
    for task in tasks:
        task_dict = dict(task)
        task_dict["category_ids"] = await repo.get_task_categories(task["id"])
        result.append(task_dict)
    return result

@router.get("/{task_id}", response_model=schemas.TaskResponse)
async def get_task(task_id: int, repo: TaskRepository = Depends(get_repository)):
    task = await repo.get_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task_dict = dict(task)
    task_dict["category_ids"] = await repo.get_task_categories(task_id)
    return task_dict

@router.post("/", response_model=schemas.TaskResponse, status_code=201)
async def create_task(task: schemas.TaskCreate, repo: TaskRepository = Depends(get_repository)):
    task_id = await repo.create(task)
    created = await repo.get_by_id(task_id)
    created_dict = dict(created)
    created_dict["category_ids"] = task.category_ids
    return created_dict

@router.put("/{task_id}", response_model=schemas.TaskResponse)
async def update_task(
    task_id: int, 
    task: schemas.TaskUpdate, 
    repo: TaskRepository = Depends(get_repository)
):
    await repo.update(task_id, task)
    updated = await repo.get_by_id(task_id)
    if updated is None:
        raise HTTPException(status_code=404, detail="Task not found")
    updated_dict = dict(updated)
    updated_dict["category_ids"] = await repo.get_task_categories(task_id)
    return updated_dict

@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int, repo: TaskRepository = Depends(get_repository)):
    deleted = await repo.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")