"""
benchmark.py
------------
Runs the Section 2 counting wrappers (insertion_sort_count,
binary_search_count, linear_search_count) against real task rows
fetched from the database that seed.py populated, at three sizes.

Run with:
    python3 seed.py        # once, to populate the benchmark projects
    python3 benchmark.py

Prints results to the console and writes the same numbers to
benchmark_results.md so they can be committed and quoted in the README.
"""
import sys
import os
import copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database import SessionLocal
from backend import models
from backend.algorithms import insertion_sort_count, binary_search_count, linear_search_count

SIZES = [10, 500, 3000]
PRIORITY_RANK = {"low": 1, "medium": 2, "high": 3}


def load_snapshot(db, size):
    project = (
        db.query(models.Project)
        .filter(models.Project.name == f"Benchmark-{size}")
        .first()
    )
    if not project:
        raise RuntimeError(
            f"No Benchmark-{size} project found. Run `python3 seed.py` first."
        )
    tasks = db.query(models.Task).filter(models.Task.project_id == project.id).all()
    return [
        {"id": t.id, "title": t.title, "priority": t.priority, "due_date": t.due_date}
        for t in tasks
    ]


def run_for_size(db, size):
    records = load_snapshot(db, size)
    for r in records:
        r["_rank"] = PRIORITY_RANK[r["priority"]]

    lines = [f"\n### Size = {size} tasks\n"]

    # --- insertion_sort_count: random / best-case / worst-case input ---
    random_input = copy.deepcopy(records)
    sort_comparisons_random = insertion_sort_count(random_input, "_rank")

    already_sorted = copy.deepcopy(random_input)  # random_input is now sorted
    sort_comparisons_best = insertion_sort_count(already_sorted, "_rank")

    reverse_sorted = list(reversed(copy.deepcopy(already_sorted)))
    sort_comparisons_worst = insertion_sort_count(reverse_sorted, "_rank")

    lines.append(
        f"- insertion_sort_count (random order):    {sort_comparisons_random:>10} comparisons"
    )
    lines.append(
        f"- insertion_sort_count (already sorted, best case): {sort_comparisons_best:>10} comparisons"
    )
    lines.append(
        f"- insertion_sort_count (reverse sorted, worst case): {sort_comparisons_worst:>10} comparisons"
    )

    # --- search: build a title index, run present + absent lookups ---
    index = [{"id": r["id"], "title": r["title"]} for r in records]
    sorted_index = copy.deepcopy(index)
    insertion_sort_count(sorted_index, "title")  # sort first (not timed here)

    present_title = sorted_index[len(sorted_index) // 2]["title"]  # a real, present title
    absent_title = "__DOES_NOT_EXIST__"

    bs_present = binary_search_count(sorted_index, present_title, "title")
    bs_absent = binary_search_count(sorted_index, absent_title, "title")
    ls_present = linear_search_count(index, present_title, "title")
    ls_absent = linear_search_count(index, absent_title, "title")

    lines.append(f"- binary_search_count (present):  index={bs_present['index']:<6} comparisons={bs_present['comparison_count']}")
    lines.append(f"- binary_search_count (absent):   index={bs_absent['index']:<6} comparisons={bs_absent['comparison_count']}")
    lines.append(f"- linear_search_count (present):  index={ls_present['index']:<6} comparisons={ls_present['comparison_count']}")
    lines.append(f"- linear_search_count (absent):   index={ls_absent['index']:<6} comparisons={ls_absent['comparison_count']}")

    return lines


def main():
    db = SessionLocal()
    all_lines = ["# TaskFlow — Algorithm Benchmark Results", ""]
    all_lines.append(
        "Counted comparisons from the Section 2 counting wrappers "
        "(insertion_sort_count, binary_search_count, linear_search_count), "
        "run against real rows seeded by seed.py."
    )
    try:
        for size in SIZES:
            block = run_for_size(db, size)
            all_lines.extend(block)
            for line in block:
                print(line)
    finally:
        db.close()

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "benchmark_results.md")
    with open(out_path, "w") as f:
        f.write("\n".join(all_lines) + "\n")
    print(f"\nResults written to {out_path}")


if __name__ == "__main__":
    main()