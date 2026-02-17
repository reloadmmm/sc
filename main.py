from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import database
from routers import tasks, categories
import uvicorn

app = FastAPI(title="Todo API", docs_url="/swagger")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tasks.router)
app.include_router(categories.router)

@app.on_event("startup")
async def startup():
    await database.connect()
    print("База данных подключена")

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()
    print("База данных отключена")

@app.get("/")
async def root():
    return {"message": "Todo API", "docs": "/swagger"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)