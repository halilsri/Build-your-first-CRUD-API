# Project Description
This project primarily aims to create a CRUD (Create, Read, Update, Delete) API using Python FastAPI framework for the individual. A person can view, delete, update or create a new task using this api.

# How to Run the API
After pasting the whole code, you need to enter the terminal and write this command: "fastapi dev". After that go to this url: "http://localhost:8000/docs" and you will see a UI to observe the api easier.

# API Endpoints
GET -> /tasks/{tasks_id} - Returns the task given its ID.
POST -> /tasks - Creates a new task.
GET -> /tasks - Returns the list of all tasks.
PUT -> /tasks/{tasks_id} - Updates the task given its ID.
DELETE -> /tasks/{tasks_id} - Deletes the task given its ID.

# Pasted curl -i output
HTTP/1.1 200 OK
date: Mon, 20 Jul 2026 21:15:09 GMT
server: uvicorn
content-length: 56
content-type: application/json
{"id":1,"title":"Meeting with your mentor","done":false}

# Swagger Screenshot
![Swagger Screenshot](images/swagger.png)

# Why SQLite
SQLite is a very basic database application working on a single file with zero setup. Also, it does not delete any data after restart, literally survives.

# SQLite Screenshot
![SQLite Screenshot](images/SQLite.png)

# Example Query
SELECT * FROM tasks WHERE done = 1;

# Run command for Docker
docker run --name taskdb -e POSTGRES_PASSWORD=dev -e POSTGRES_DB=tasks -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:16

# Containerized Task API
A RESTful Task CRUD API built with FastAPI and PostgreSQL, containerized using Docker and Docker Compose. This project transitions storage from an in-memory and SQLite setup to a production-ready, multi-container PostgreSQL architecture that spins up with a single command.

# The one command to run everything
docker compose up

# curl -i output
curl.exe -i http://localhost:3000/tasks
HTTP/1.1 200 OK
date: Tue, 18 Aug 2026 19:50:07 GMT
server: uvicorn
content-length: 265
content-type: application/json

[{"id":1,"title":"Meeting with your mentor","done":false},{"id":2,"title":"Checking the Emails","done":true},{"id":3,"title":"Learning a new framework","done":false},{"id":4,"title":"Adding a new skill","done":false},{"id":5,"title":"Going to the gym","done":true}]

# Select Query Screenshot
![Select Query Screenshot](images/select.png)

# Data Table Screenshot
![Data Table Screenshot](images/dt.png)

# Auth - Login & Protect API
A secure RESTful API built with **FastAPI** and **Supabase Auth**. This project handles user authentication (Sign Up, Log In, Log Out), validates JSON Web Tokens (JWTs), and guards protected routes using FastAPI's dependency injection system with HTTPBearer.

## Quick Setup
git clone <YOUR_GITHUB_REPO_URL>
cd <YOUR_PROJECT_DIRECTORY>
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
# Install dependencies
pip install -r requirements.txt
# variables to set
cp .env.example .env

# API Reference
/public/info -> Auth not requires
/auth/signup -> Auth not requires
/auth/login -> Auth not requires
/auth/logout -> Bearer <token>
/protected/profile -> Bearer <token>

# Swagger UI Auth
![Swagger UI Auth Screenshot](images/swagger_ui_auth.png)