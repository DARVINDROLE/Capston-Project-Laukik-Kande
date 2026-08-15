"""
schemas.py
----------
Pydantic models used for request validation and response serialization.
Kept separate from models.py (the ORM layer) on purpose: these describe
the *API contract*, not the table structure.
"""
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict


# ---------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------
class UserCreate(BaseModel):
    name: str
    email: EmailStr

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be blank")
        return v.strip()


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------
# Project schemas
# ---------------------------------------------------------------------
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    owner_id: int

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be blank")
        return v.strip()


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------
# Task schemas
# ---------------------------------------------------------------------
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    # Field constraint (Section 1, Task 4): priority is restricted to a
    # closed 3-value set via a regex pattern.
    priority: str = Field(
        default="medium",
        pattern="^(low|medium|high)$",
        description="Must be one of: low, medium, high",
    )
    due_date: Optional[str] = None
    status: str = "pending"
    project_id: int

    # Custom validator (Section 1, Task 4): reject a blank title after
    # trimming whitespace.
    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        return stripped


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    """All fields optional so PUT/PATCH can update a subset."""
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = Field(default=None, pattern="^(low|medium|high)$")
    due_date: Optional[str] = None
    status: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_blank_if_present(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        stripped = v.strip()
        if not stripped:
            raise ValueError("title must not be blank")
        return stripped


class TaskOut(TaskBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------
# Quick-add schema (Section 3)
# ---------------------------------------------------------------------
class QuickAddRequest(BaseModel):
    """
    Intentionally does NOT reject a blank/whitespace-only description:
    that's a valid input to the mock parser (it falls back to the
    "Untitled task" title), not a validation error. A genuinely missing
    `description` field still 422s automatically because it's required.
    """
    description: str
    project_id: int


# ---------------------------------------------------------------------
# Stats schema (Section 1, Task 5)
# ---------------------------------------------------------------------
class ProjectStats(BaseModel):
    project_id: int
    project_name: str
    task_count: int
    pending_count: int
    in_progress_count: int
    done_count: int