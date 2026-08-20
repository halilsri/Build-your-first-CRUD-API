from fastapi import FastAPI, Path, Body, Header, Depends
from pydantic import BaseModel, Field
from typing import Optional, Annotated
from fastapi import HTTPException
import psycopg
import os
from supabase import create_client, Client
from psycopg.rows import dict_row
from dotenv import load_dotenv

app = FastAPI()

load_dotenv()

url: str = os.getenv("SUPABASE_URL")
key: str = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(url, key)

class AuthCredentials(BaseModel):
    email: str = Field(examples=[""])
    password: str = Field(examples=[""])

@app.post("/auth/signup", status_code=201)
def sign_up(new_account: Annotated[AuthCredentials, Body(description="A new account will be created")]):
    if not new_account.email.strip() or not new_account.password.strip():
        raise HTTPException(status_code=400, detail="Email or password is empty")

    try:
        response = supabase.auth.sign_up(
            {
                "email": new_account.email,
                "password": new_account.password
            }
        )
        return dict(response.user)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/login", status_code=200)
def log_in(the_account: AuthCredentials):
    if not the_account.email.strip() or not the_account.password.strip():
        raise HTTPException(status_code=400, detail="Email or password is empty")

    try:
        response = supabase.auth.sign_in_with_password(
            {
                "email": the_account.email,
                "password": the_account.password
            }
        )
        return {
            "Access Token" : response.session.access_token,
            "Refresh Token" : response.session.refresh_token
        }
    
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

@app.get("/public/info", status_code=200)
def get_public():
    return {"message": "Welcome to the public API", 
            "status": "running"}

def get_current_user(authorization: Optional[str]):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split()[1].strip()
    try:
        return supabase.auth.get_user(token)
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e)) 

@app.get("/protected/profile", status_code=200)
def get_authorize(response = Depends(get_current_user)):
    return {
        "id" : response.user.id,
        "email" : response.user.email,
        "created date" : response.user.created_at
    }

@app.post("/auth/logout", status_code=204)
def log_out(user = Depends(get_current_user)):
    supabase.auth.sign_out()
    return {
        "Message" : "Log out successfull"
    }

@app.get("/protected/dashboard", status_code=200)
def get_dashboard(response = Depends(get_current_user)):
    return {
        "id" : response.user.id,
        "email" : response.user.email,
        "created date" : response.user.created_at
    }

    

''' with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
    with con.cursor() as cur:
        cur.execute(
            """CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT, done BOOLEAN)"""
        )
        con.commit()

        cur.execute("SELECT COUNT(*) FROM tasks")
        num_tasks = cur.fetchone()['count']
        if num_tasks == 0:
            cur.execute("INSERT INTO tasks (title, done) VALUES (%s, %s)", ('Meeting with your mentor', False))
            cur.execute("INSERT INTO tasks (title, done) VALUES (%s, %s)", ('Checking the Emails', True))
            cur.execute("INSERT INTO tasks (title, done) VALUES (%s, %s)", ('Learning a new framework', False))
            con.commit()

@app.get("/tasks")
def get_list():
    with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM tasks")
            tasks = cur.fetchall()
            return tasks
    
@app.get("/tasks/{task_id}")
def get_task(task_id: Annotated[int, Path(description="The ID of the task to get")]):
    with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM tasks WHERE id = %s", [task_id])
            row = cur.fetchone()
            if row is not None:
                return row
            
            raise HTTPException(status_code=404, detail={"error":"Task not found"})

class Task(BaseModel):
    title: str
    done: bool

@app.post("/tasks", status_code=201)
def post_task(newtask: Annotated[Task, Body(description="A new task will be added")]):
     if not newtask.title.strip():
        raise HTTPException(status_code=400)
     
     with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
            with con.cursor() as cur:
                cur.execute("INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING *", (newtask.title, newtask.done))
                con.commit()
                return cur.fetchone()
    
class UpdateTask(BaseModel):
    title : Optional[str] = Field(default=None, examples=[""])
    done : Optional[bool] = Field(default=None, examples=[None])

@app.put("/tasks/{task_id}")
def edit_task(task_id: Annotated[int, Path(description="Enter the id of the task you want to update")], edittask: UpdateTask):
    with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            if not edittask.title and edittask.done is not None:
                cur.execute("UPDATE tasks SET done = %s WHERE id = %s", (edittask.done, task_id))
                con.commit()
            elif edittask.title and edittask.done is None:
                if not edittask.title.strip():
                    raise HTTPException(status_code=400)
                cur.execute("UPDATE tasks SET title = %s WHERE id = %s", (edittask.title, task_id))
                con.commit()
            elif edittask.title and edittask.done is not None:
                if not edittask.title.strip():
                    raise HTTPException(status_code=400)
                cur.execute("UPDATE tasks SET title = %s, done = %s WHERE id = %s", (edittask.title, edittask.done, task_id))
                con.commit()
            else:
                pass

            cur.execute("SELECT * FROM tasks WHERE id = %s", [task_id])
            updated_row = cur.fetchone()

            if updated_row is None:
                raise HTTPException(status_code=404)

            return updated_row

@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: Annotated[int, Path(description="Enter the ID of the task you want to delete")]):
     with psycopg.connect(os.getenv("DATABASE_URL"), row_factory=dict_row) as con:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM tasks WHERE id = %s", [task_id])
            deleted_row = cur.fetchone()
            if deleted_row is None:
                raise HTTPException(status_code=404)

            cur.execute("DELETE FROM tasks WHERE id = %s", [task_id])
            con.commit()
'''