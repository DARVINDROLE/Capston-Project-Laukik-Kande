"""
models.py
---------
SQLAlchemy ORM models for the three related tables that back the whole
app: users, projects, tasks.

    users (1) ----< projects (1) ----< tasks

- projects.owner_id is a FK -> users.id
- tasks.project_id is a FK -> projects.id

Relationships are wired both directions with back_populates so that,
for any loaded object, `a_user.projects`, `a_project.tasks`, and
`a_task.project` all resolve correctly without extra queries written
by hand.
"""
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)

    
    projects = relationship(
        "Project", back_populates="owner", cascade="all, delete-orphan"
    )


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="projects")
   
    tasks = relationship(
        "Task", back_populates="project", cascade="all, delete-orphan"
    )


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
   
    priority = Column(String, nullable=False, default="medium")
    
    due_date = Column(String, nullable=True)
    status = Column(String, nullable=False, default="pending")
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)

    project = relationship("Project", back_populates="tasks")

    __table_args__ = (
        CheckConstraint(
            "priority in ('low', 'medium', 'high')", name="ck_task_priority"
        ),
    )