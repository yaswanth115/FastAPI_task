import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional

from . import models, schemas, crud, security
from .database import engine, Base, get_db

# Create database tables on application startup
Base.metadata.create_all(bind=engine)

tags_metadata = [
    {
        "name": "Authentication",
        "description": "Authentication operations, including sign up, login (exchanging username/password for a JWT), and user profile checks.",
    },
    {
        "name": "Tasks",
        "description": "Secure operations to manage task items. Accessible only by the authenticated creator of the task.",
    }
]

app = FastAPI(
    title="TaskSphere API",
    description="""
    🚀 **TaskSphere API** is a secure, high-performance Task Manager API with JWT Authentication.
    
    ### Features:
    * **User Accounts**: Register, login, and verify profile stats.
    * **Secure Tasks (CRUD)**: Manage tasks scoped entirely to your authenticated session.
    * **Search & Filters**: Query tasks by text query or status (Pending/Completed).
    * **Interactive GUI**: Fully functional SPA front-end portal served at root `/`.
    """,
    version="2.0.0",
    openapi_tags=tags_metadata
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

# Dependency to retrieve and validate currently logged-in user
def get_current_user(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)) -> models.User:
    payload = security.decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found in system",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def read_root():
    current_dir = os.path.dirname(os.path.realpath(__file__))
    template_path = os.path.join(current_dir, "templates", "index.html")
    try:
        with open(template_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content, status_code=200)
    except Exception as e:
        return HTMLResponse(content=f"<h3>Error loading index.html: {str(e)}</h3>", status_code=500)

# --- AUTHENTICATION ROUTES ---

@app.post("/auth/signup", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED, tags=["Authentication"], summary="Register a new user")
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user account:
    - **email**: Must be a unique email address
    - **full_name**: User's display name
    - **password**: Access password (at least 6 characters, hashed before storage)
    """
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email address is already registered"
        )
    return crud.create_user(db=db, user=user)

@app.post("/auth/login", response_model=schemas.TokenResponse, tags=["Authentication"], summary="Log in user to retrieve JWT token")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Authenticate user using email and password. Returns a JWT Bearer token:
    - **username**: User's registered email
    - **password**: Plain password text
    """
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Generate Access Token
    access_token = security.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/auth/me", response_model=schemas.UserResponse, tags=["Authentication"], summary="Get profile details of the logged in user")
def get_me(current_user: models.User = Depends(get_current_user)):
    """
    Returns the current user details for the active JWT session.
    """
    return current_user

# --- PROTECTED TASK ROUTES ---

@app.post("/tasks", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Tasks"], summary="Create a new task")
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Create a task item owned by the logged-in user:
    - **title**: Name of the task
    - **description**: Detailed notes (optional)
    - **status**: Status (defaults to "Pending")
    """
    return crud.create_task(db=db, task=task, user_id=current_user.id)

@app.get("/tasks", response_model=List[schemas.TaskResponse], tags=["Tasks"], summary="Get list of all tasks for logged in user")
def read_tasks(
    search: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieve current user's tasks with search filters and pagination:
    - **search**: Match text query in title or description (optional)
    - **status**: Filter tasks by status ("Pending" or "Completed") (optional)
    - **skip**: Offset database index for pagination (default: 0)
    - **limit**: Maximum tasks to return (default: 100)
    """
    return crud.get_tasks(db=db, user_id=current_user.id, skip=skip, limit=limit, search=search, status=status)

@app.get("/tasks/{task_id}", response_model=schemas.TaskResponse, tags=["Tasks"], summary="Get specific task details by ID")
def read_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Retrieve details of a specific task item using its ID. Returns `404 Not Found` if task doesn't exist or belongs to another user.
    """
    db_task = crud.get_task(db=db, task_id=task_id, user_id=current_user.id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found or access denied")
    return db_task

@app.put("/tasks/{task_id}", response_model=schemas.TaskResponse, tags=["Tasks"], summary="Update an existing task")
def update_task(task_id: int, task: schemas.TaskUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Update details (title, description, status) of a specific task item. Returns `404 Not Found` if task doesn't exist or belongs to another user.
    """
    db_task = crud.get_task(db=db, task_id=task_id, user_id=current_user.id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found or access denied")
    return crud.update_task(db=db, db_task=db_task, task=task)

@app.delete("/tasks/{task_id}", status_code=status.HTTP_200_OK, tags=["Tasks"], summary="Delete a task by ID")
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Delete a specific task item. Returns `404 Not Found` if task doesn't exist or belongs to another user.
    """
    db_task = crud.get_task(db=db, task_id=task_id, user_id=current_user.id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found or access denied")
    crud.delete_task(db=db, db_task=db_task)
    return {"message": f"Task {task_id} deleted successfully"}
