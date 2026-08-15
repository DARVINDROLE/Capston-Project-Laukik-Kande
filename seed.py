"""
seed.py
-------
Seeds the real TaskFlow database with three snapshots of realistic
size (10 / 500 / 3000 tasks) so benchmark.py can run the Section 2
counting wrappers against actual rows fetched from the database, not
a disconnected sample.

Each snapshot lives in its own project ("Benchmark-10", "Benchmark-500",
"Benchmark-3000") so benchmark.py can pull exactly one size at a time
by filtering on project_id.

Run with:
    python3 seed.py
"""
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import Base, engine, SessionLocal
from backend import models

Base.metadata.create_all(bind=engine)

SIZES = [10, 500, 3000]
PRIORITIES = ["low", "medium", "high"]
DUE_DATE_HINTS = [None, "tomorrow", "next friday", "monday", "next week", "today"]

TITLE_WORDS = [
    "Restock", "Audit", "Fix", "Calibrate", "Inspect", "Replace",
    "Reboot", "Clean", "Label", "Reorganize", "Update", "Verify",
]
TITLE_SUBJECTS = [
    "scanner", "shelf", "cold-storage unit", "delivery bike", "POS terminal",
    "packing station", "inventory sheet", "conveyor belt", "backup generator",
    "barcode printer",
]


def make_title(i):
    # Guarantee every title is unique so search-by-exact-title benchmarks
    # have a well-defined single match.
    return f"{random.choice(TITLE_WORDS)} {random.choice(TITLE_SUBJECTS)} #{i}"


def seed():
    db = SessionLocal()
    try:
        user = db.query(models.User).filter(models.User.email == "benchmark@taskflow.dev").first()
        if not user:
            user = models.User(name="Benchmark Runner", email="benchmark@taskflow.dev")
            db.add(user)
            db.commit()
            db.refresh(user)

        for size in SIZES:
            project_name = f"Benchmark-{size}"
            project = db.query(models.Project).filter(models.Project.name == project_name).first()
            if project:
                # Already seeded in a previous run -- skip to keep seed.py
                # idempotent.
                print(f"{project_name}: already has a project (id={project.id}), skipping.")
                continue

            project = models.Project(
                name=project_name,
                description=f"Synthetic benchmark snapshot, {size} tasks",
                owner_id=user.id,
            )
            db.add(project)
            db.commit()
            db.refresh(project)

            rows = []
            for i in range(size):
                rows.append(
                    {
                        "title": make_title(i),
                        "description": None,
                        "priority": random.choice(PRIORITIES),
                        "due_date": random.choice(DUE_DATE_HINTS),
                        "status": "pending",
                        "project_id": project.id,
                    }
                )
            db.bulk_insert_mappings(models.Task, rows)
            db.commit()
            print(f"{project_name}: seeded {size} tasks under project_id={project.id}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()