from fastapi import FastAPI, Path, Body
from pydantic import BaseModel
from typing import Optional, Annotated
from fastapi import HTTPException
import psycopg
from psycopg.rows import dict_row
from dotenv import dotenv_values

app = FastAPI()

with psycopg.connect(dotenv_values(".env").get("DATABASE_URL"), row_factory=dict_row) as con:
    with con.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT, done BOOLEAN)"""
        )
        con.commit()

        cur.execute("SELECT COUNT(*) FROM tasks")
        num_tasks = cur.fetchone()['count']
        if num_tasks == 0:
            cur.execute(
                "INSERT INTO tasks VALUES (1, 'Meeting with your mentor', False)"
            )
            cur.execute(
                "INSERT INTO tasks VALUES (2, 'Checking the Emails', True)"
            )
            cur.execute(
                "INSERT INTO tasks VALUES (3, 'Learning a new framework', False)"
            )
            con.commit()

@app.get("/tasks")
async def get_list():
    with psycopg.connect(dotenv_values(".env").get("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM tasks")
            tasks = cur.fetchall()
            return tasks
    
@app.get("/tasks/{task_id}")
async def get_task(task_id: Annotated[int, Path(description="The ID of the task to get")]):
    with psycopg.connect(dotenv_values(".env").get("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM tasks WHERE id = %s", [task_id])
            row = cur.fetchone()
            if row is not None:
                return row
            
            raise HTTPException(status_code=404, detail={"error":"Task not found"})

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
    if not edittask.title.strip():
            raise HTTPException(status_code=400)

    cur.execute("UPDATE tasks SET title = ?, done = ? WHERE id = ?", (edittask.title, edittask.done, task_id))
    con.commit()

    if cur.rowcount == 0:
        raise HTTPException(status_code=404)
    
    return {
        "id": task_id,
        "title": edittask.title,
        "done": edittask.done
    }

@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: Annotated[int, Path(description="Enter the ID of the task you want to delete")]):
    cur.execute("DELETE FROM tasks WHERE id = ?", [task_id])
    con.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404)

    

