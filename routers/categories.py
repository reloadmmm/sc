from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
import schemas
from crud import CategoryRepository
from database import database

router = APIRouter(prefix="/categories", tags=["categories"])

def get_repository():
    return CategoryRepository(database)

@router.get("/", response_model=List[schemas.CategoryResponse])
async def get_categories(repo: CategoryRepository = Depends(get_repository)):
    categories = await repo.get_all()
    result = []
    for category in categories:
        category_dict = dict(category)
        category_dict["task_ids"] = await repo.get_category_tasks(category["id"])
        result.append(category_dict)
    return result

@router.get("/{category_id}", response_model=schemas.CategoryResponse)
async def get_category(category_id: int, repo: CategoryRepository = Depends(get_repository)):
    category = await repo.get_by_id(category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    category_dict = dict(category)
    category_dict["task_ids"] = await repo.get_category_tasks(category_id)
    return category_dict

@router.post("/", response_model=schemas.CategoryResponse, status_code=201)
async def create_category(
    category: schemas.CategoryCreate, 
    repo: CategoryRepository = Depends(get_repository)
):
    category_id = await repo.create(category)
    created = await repo.get_by_id(category_id)
    created_dict = dict(created)
    created_dict["task_ids"] = []
    return created_dict

@router.put("/{category_id}", response_model=schemas.CategoryResponse)
async def update_category(
    category_id: int,
    category: schemas.CategoryUpdate,
    repo: CategoryRepository = Depends(get_repository)
):
    await repo.update(category_id, category)
    updated = await repo.get_by_id(category_id)
    if updated is None:
        raise HTTPException(status_code=404, detail="Category not found")
    updated_dict = dict(updated)
    updated_dict["task_ids"] = await repo.get_category_tasks(category_id)
    return updated_dict

@router.delete("/{category_id}", status_code=204)
async def delete_category(
    category_id: int,
    repo: CategoryRepository = Depends(get_repository)
):
    deleted = await repo.delete(category_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Category not found")