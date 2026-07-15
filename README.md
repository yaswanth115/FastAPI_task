# TaskSphere - Premium FastAPI Task Manager API

TaskSphere is a simple, high-performance task management backend application built with **FastAPI**, **SQLite**, and **SQLAlchemy ORM**. It features robust request validation using **Pydantic** and serves an elegant, modern dark-violet glassmorphic UI dashboard to interact with the API endpoints directly from the browser.

---

## Features
- **Create Task**: Create new tasks with title, description, and status.
- **Read Tasks**: View all tasks with real-time statistics (total, pending, completed) and filter by status.
- **Update Task**: Update task titles, description, or mark tasks as completed/pending.
- **Delete Task**: Permanently remove tasks from the database.
- **Pydantic Validation**: Automatic schema enforcement and data validation.
- **Interactive UI**: Clean, glassmorphic Single Page App front-end served at root `/`.
- **API Documentation**: Automatic Swagger documentation generated at `/docs`.

---

## Technical Stack
- **Framework**: FastAPI
- **Database**: SQLite
- **ORM**: SQLAlchemy
- **Data Validation**: Pydantic
- **ASGI Server**: Uvicorn
- **UI Front-End**: HTML5, CSS3 (Vanilla), JavaScript (Fetch API)

---

## Project Structure
```text
d:\FastAPI-Task\
├── app\
│   ├── templates\
│   │   └── index.html      # Glassmorphic SPA Dashboard Front-End
│   ├── __init__.py         # Package Marker
│   ├── database.py         # SQLAlchemy & SQLite engine setup
│   ├── models.py           # SQLAlchemy Task database model
│   ├── schemas.py          # Pydantic request/response schemas
│   ├── crud.py             # Database CRUD functions
│   └── main.py             # FastAPI App initialisation & routes
├── requirements.txt        # Third-party dependencies
└── README.md               # Setup and API documentation
```

---

## Setup & Running Locally

### 1. Prerequisite
Ensure Python 3.8+ is installed on your machine.

### 2. Set Up Virtual Environment
If you haven't already, create a virtual environment in the project directory:
```bash
python -m venv venv
```

Activate the virtual environment:
- **Windows (PowerShell)**:
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **Windows (CMD)**:
  ```cmd
  .\venv\Scripts\activate.bat
  ```
- **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the API Server
Start the Uvicorn ASGI server:
```bash
python -m uvicorn app.main:app --reload
```
The server will start on [http://127.0.0.1:8000](http://127.0.0.1:8000).

---

## API Endpoints & Swagger Documentation

FastAPI generates automatic interactive documentation. With the server running, visit:
- **Interactive API Documentation (Swagger UI)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Alternative Documentation (ReDoc)**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### Summary of REST Endpoints

| HTTP Method | Endpoint | Description | Request Body | Response Status |
|---|---|---|---|---|
| **GET** | `/` | Serves the task management dashboard UI | None | `200 OK` |
| **GET** | `/tasks` | Retrieves a list of all tasks | None | `200 OK` |
| **GET** | `/tasks/{id}` | Retrieves details for a specific task | None | `200 OK` / `404 Not Found` |
| **POST** | `/tasks` | Adds a new task to the list | `TaskCreate` | `201 Created` |
| **PUT** | `/tasks/{id}` | Updates details of an existing task | `TaskUpdate` | `200 OK` / `404 Not Found` |
| **DELETE** | `/tasks/{id}` | Deletes a task from the database | None | `200 OK` / `404 Not Found` |

### Sample Schemas

#### Task Schema
```json
{
  "title": "Build FastAPI Assignment",
  "description": "Develop and verify the REST API task manager backend.",
  "status": "Pending" // Allowed: "Pending", "Completed"
}
```
