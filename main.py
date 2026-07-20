from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

myapi = { "name": "Task API",
          "version": "1.0", 
          "endpoints": ["/tasks"] 
        }


@app.get("/get-api")
async def get_api():
    return myapi

health = {
    "status": "ok"
}

@app.get("/health")
async def get_health():
    return health

tasks = [
    {
        "id" : 1,
        "title": "Meeting with your mentor",
        "done" : False
    },
    {
        "id" : 2,
        "title": "Checking the LinkedIn",
        "done": True
    },
    {
        "id": 3,
        "title": "Learning a new framework",
        "done": False
    }
]

@app.get("/tasks")
async def get_list():
    return tasks

@app.get("/tasks/{task_id}")
async def get_task(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return {"error": "Task 99 not found"}

class Task(BaseModel):
    title: str


@app.post("/tasks", status_code=201)
async def post_task(newtask: Task):
    next_id = max(task["id"] for task in tasks) + 1
    
    add_task = {
        "id": next_id,
        "title": newtask.title,
        "done": False
    }
    tasks.append(add_task)
    return add_task


