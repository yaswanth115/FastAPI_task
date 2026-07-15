from typing import Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr

# User Pydantic Schemas
class UserBase(BaseModel):
    email: EmailStr = Field(..., description="Unique email address of the user")
    full_name: str = Field(..., min_length=1, max_length=100, description="Full name of the user")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password (must be at least 6 characters)")

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True

# Token Schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Task Pydantic Schemas
class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="The title of the task")
    description: Optional[str] = Field(None, description="A detailed description of the task")
    status: Literal["Pending", "Completed"] = Field("Pending", description="The status of the task")

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=100, description="The title of the task")
    description: Optional[str] = Field(None, description="A detailed description of the task")
    status: Optional[Literal["Pending", "Completed"]] = Field(None, description="The status of the task")

class TaskResponse(TaskBase):
    id: int
    user_id: int

    class Config:
        orm_mode = True
        from_attributes = True
