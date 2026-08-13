from fastapi import FastAPI, Path, Body
from pydantic import BaseModel
from typing import Optional, Annotated
from fastapi import HTTPException
import sqlite3

con = sqlite3.connect("tasks.db")
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute(
    """CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT, done BOOLEAN)"""
)
con.commit()

cur.execute("SELECT COUNT(*) FROM tasks")
num_tasks = cur.fetchone()[0]

if num_tasks == 0:
    cur.execute(
        "INSERT INTO tasks VALUES (1, 'Meeting with your mentor', 0)"
    )
    cur.execute(
        "INSERT INTO tasks VALUES (2, 'Checking the Emails', 1)"
    )
    cur.execute(
        "INSERT INTO tasks VALUES (3, 'Learning a new framework', 0)"
    )

    con.commit()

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

@app.get("/tasks")
async def get_list():
    cur.execute("SELECT * FROM tasks")
    tasks = [dict(row) for row in cur.fetchall()]
    return tasks
    
@app.get("/tasks/{task_id}")
async def get_task(task_id: Annotated[int, Path(description="The ID of the task to get")]):
    cur.execute("SELECT * FROM tasks WHERE id = ?", [task_id])
    row = cur.fetchone()
    if row is not None:
        return dict(row)
    
    raise HTTPException(status_code=404)

class Task(BaseModel):
    title: str
    done: bool = False

@app.post("/tasks", status_code=201)
async def post_task(newtask: Annotated[Task, Body(description="A new task will be added")]):
    if not newtask.title.strip():
        raise HTTPException(status_code=400)
    
    cur.execute("INSERT INTO tasks (title, done) VALUES (?, ?)", (newtask.title, newtask.done))
    new_id = cur.lastrowid
    con.commit()
    return {
        "id": new_id,
        "title": newtask.title,
        "done": newtask.done
    }
    

class UpdateTask(BaseModel):
    title : Optional[str] = None
    done : Optional[bool] = None

@app.put("/tasks/{task_id}")
async def edit_task(task_id: Annotated[int, Path(description="Enter the id of the task you want to update")], edittask: UpdateTask):
    update_task = None
    for task in tasks:
        if task["id"] == task_id:
            update_task = task
            break

    if update_task is None:
        raise HTTPException(status_code=404)

    if edittask.title != None:
        update_task["title"] = edittask.title
    
    if edittask.done != None:
        update_task["done"] = edittask.done

    return update_task

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: Annotated[int, Path(description="Enter the ID of the task you want to delete")]):
    deleted_task = None
    for task in tasks:
        if task["id"] == task_id:
            deleted_task = task
            tasks.remove(task)
            raise HTTPException(status_code=204)

    if deleted_task is None:
        raise HTTPException(status_code=404)
    

