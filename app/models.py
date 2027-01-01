from typing import Literal, Optional
from pydantic import BaseModel, Field


class CourseCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=20)
    name: str = Field(..., min_length=2, max_length=100)
    instructor: str = Field(default="", max_length=100)


class CourseUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=2, max_length=20)
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    instructor: Optional[str] = Field(default=None, max_length=100)


class AssignmentCreate(BaseModel):
    course_id: int
    title: str = Field(..., min_length=2, max_length=150)
    description: str = Field(default="", max_length=500)
    due_date: str = Field(default="", max_length=20)
    priority: Literal["low", "medium", "high"] = "medium"
    status: Literal["todo", "in_progress", "done"] = "todo"


class AssignmentUpdate(BaseModel):
    course_id: Optional[int] = None
    title: Optional[str] = Field(default=None, min_length=2, max_length=150)
    description: Optional[str] = Field(default=None, max_length=500)
    due_date: Optional[str] = Field(default=None, max_length=20)
    priority: Optional[Literal["low", "medium", "high"]] = None
    status: Optional[Literal["todo", "in_progress", "done"]] = None


class StatusUpdate(BaseModel):
    status: Literal["todo", "in_progress", "done"]
