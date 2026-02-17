from databases import Database
import models
import schemas
from sqlalchemy import insert, select, update, delete
from typing import List, Optional
import datetime  

class TaskRepository:
    def __init__(self, database: Database):
        self.database = database

    async def get_all(self, completed: Optional[bool] = None, skip: int = 0, limit: int = 10) -> list:
        query = select(models.tasks)
        if completed is not None:
            query = query.where(models.tasks.c.is_completed == completed)
        query = query.offset(skip).limit(limit)
        return await self.database.fetch_all(query)

    async def get_by_id(self, task_id: int):
        query = select(models.tasks).where(models.tasks.c.id == task_id)
        return await self.database.fetch_one(query)

    async def get_task_categories(self, task_id: int) -> List[int]:
        query = select(models.task_categories.c.category_id).where(
            models.task_categories.c.task_id == task_id
        )
        result = await self.database.fetch_all(query)
        return [row["category_id"] for row in result]

    async def create(self, task: schemas.TaskCreate) -> int:
        query = insert(models.tasks).values(
            title=task.title,
            description=task.description,
            is_completed=False,
            created_at=datetime.datetime.utcnow()
        )
        task_id = await self.database.execute(query)
        
        for cat_id in task.category_ids:
            link_query = insert(models.task_categories).values(
                task_id=task_id,
                category_id=cat_id
            )
            await self.database.execute(link_query)
        
        return task_id

    async def update(self, task_id: int, task: schemas.TaskUpdate) -> bool:
        values = {k: v for k, v in task.dict(exclude={'category_ids'}).items() if v is not None}
        if values:
            query = update(models.tasks).where(models.tasks.c.id == task_id).values(**values)
            await self.database.execute(query)
        
        if task.category_ids is not None:
            delete_query = delete(models.task_categories).where(
                models.task_categories.c.task_id == task_id
            )
            await self.database.execute(delete_query)
            
            for cat_id in task.category_ids:
                insert_query = insert(models.task_categories).values(
                    task_id=task_id,
                    category_id=cat_id
                )
                await self.database.execute(insert_query)
        
        return True

    async def delete(self, task_id: int) -> bool:
        delete_links = delete(models.task_categories).where(
            models.task_categories.c.task_id == task_id
        )
        await self.database.execute(delete_links)
        
        query = delete(models.tasks).where(models.tasks.c.id == task_id)
        result = await self.database.execute(query)
        return result > 0


class CategoryRepository:
    def __init__(self, database: Database):
        self.database = database

    async def get_all(self) -> list:
        query = select(models.categories)
        return await self.database.fetch_all(query)

    async def get_by_id(self, category_id: int):
        query = select(models.categories).where(models.categories.c.id == category_id)
        return await self.database.fetch_one(query)

    async def get_category_tasks(self, category_id: int) -> List[int]:
        query = select(models.task_categories.c.task_id).where(
            models.task_categories.c.category_id == category_id
        )
        result = await self.database.fetch_all(query)
        return [row["task_id"] for row in result]

    async def create(self, category: schemas.CategoryCreate) -> int:
        query = insert(models.categories).values(
            name=category.name,
            description=category.description
        )
        return await self.database.execute(query)

    async def update(self, category_id: int, category: schemas.CategoryUpdate) -> bool:
        values = {k: v for k, v in category.dict().items() if v is not None}
        if not values:
            return False
        query = update(models.categories).where(
            models.categories.c.id == category_id
        ).values(**values)
        result = await self.database.execute(query)
        return result > 0

    async def delete(self, category_id: int) -> bool:
        delete_links = delete(models.task_categories).where(
            models.task_categories.c.category_id == category_id
        )
        await self.database.execute(delete_links)
        
        query = delete(models.categories).where(models.categories.c.id == category_id)
        result = await self.database.execute(query)
        return result > 0