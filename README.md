# TaskFlow — Dark Store Engineering Ops Console

A full-stack task-and-project management platform built for Blinkit's dark-store
engineering pods: a FastAPI + SQLAlchemy backend, a hand-rolled sorting/search
engine wired into two of that backend's own endpoints, an AI-assisted "quick-add"
feature that turns a free-text sentence into a structured task, and a vanilla
HTML/CSS/JS dashboard wired to all of it end to end.

```
taskflow/
├── backend/
│   ├── main.py               # FastAPI app: all routes, middleware, CORS
│   ├── models.py              # SQLAlchemy ORM models (User, Project, Task)
│   ├── schemas.py              # Pydantic request/response models
│   ├── database.py             # engine, session factory, get_db dependency
│   ├── algorithms.py            # insertion_sort / binary_search / linear_search
│   │                              + the _count wrapper variants (Section 2)
│   ├── ai_parser.py              # mock quick-add parser + prompt builder (Section 3)
│   ├── seed.py                    # seeds 3 benchmark snapshots (10/500/3000 tasks)
│   ├── benchmark.py                 # runs the counting wrappers, writes results
│   ├── benchmark_results.md          # committed raw benchmark numbers
│   ├── check_algorithms.py            # PASS/FAIL checks script
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── script.js
└── README.md
```

---

## 1. Environment setup

```bash
cd backend
python3 -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

No API keys or paid services are required anywhere in this project. The AI
quick-add feature's mock parser (Section 3) runs with zero network calls.

---

## 2. Running the app locally

This project uses the **two-process run**. Start the backend on port 8000,
then serve `frontend/` from a separate static server on port 5500 (or 5501 —
both are already allowed in CORS).

**Terminal 1 — backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 — frontend** (any static server works; example with Python):
```bash
cd frontend
python3 -m http.server 5500
```
Then open `http://127.0.0.1:5500/index.html` in a browser. If you use VS
Code's Live Server extension instead, it defaults to port 5500 or 5501 —
both are already whitelisted in the backend's CORS config
(`FRONTEND_ORIGINS` in `main.py`); add your own origin there if you serve
from somewhere else.

The dashboard's JS (`script.js`) points at `http://127.0.0.1:8000` as the
API base URL — change `API_BASE` at the top of that file if you run the
backend on a different port.

### Seeding data for the algorithms benchmark
```bash
cd backend
python3 seed.py        # populates 3 benchmark projects: 10 / 500 / 3000 tasks
python3 benchmark.py   # runs the counting wrappers, writes benchmark_results.md
python3 check_algorithms.py   # runs the PASS/FAIL checks
```

---

## 3. Database schema

Three tables, `users (1) —< projects (1) —< tasks`:

- **users**: `id` (PK), `name` (NOT NULL), `email` (NOT NULL, UNIQUE)
- **projects**: `id` (PK), `name` (NOT NULL), `description`, `owner_id` (FK → users.id, NOT NULL)
- **tasks**: `id` (PK), `title` (NOT NULL), `description`, `priority` (NOT NULL,
  CHECK constraint restricting it to `'low' | 'medium' | 'high'`), `due_date`
  (nullable **text** column — holds either a manually entered date or an
  AI-parsed phrase like `"next friday"`), `status` (NOT NULL, default
  `"pending"`), `project_id` (FK → projects.id, NOT NULL)

Full definitions live in `backend/models.py`.

---

## 4. Endpoint reference

All responses are JSON. Base URL: `http://127.0.0.1:8000`.

### Users

**POST /users** — create
```json
// Request
{ "name": "Asha", "email": "asha@blinkit.com" }
// Response 201
{ "id": 1, "name": "Asha", "email": "asha@blinkit.com" }
```

**GET /users** — list
```json
// Response 200
[{ "id": 1, "name": "Asha", "email": "asha@blinkit.com" }]
```

### Projects

**POST /projects** — create
```json
// Request
{ "name": "Dark Store A", "owner_id": 1 }
// Response 201
{ "id": 1, "name": "Dark Store A", "description": null, "owner_id": 1 }
```

**GET /projects** — list
```json
// Response 200
[{ "id": 1, "name": "Dark Store A", "description": null, "owner_id": 1 }]
```

**GET /projects/{id}** — get by id
```json
// Response 200
{ "id": 1, "name": "Dark Store A", "description": null, "owner_id": 1 }
// Response 404 if id doesn't exist
{ "detail": "project not found" }
```

**GET /projects/{id}/stats** — statistics (SQL-aggregated, `COUNT`+`GROUP BY` via join)
```json
// Response 200
{
  "project_id": 1,
  "project_name": "Dark Store A",
  "task_count": 4,
  "pending_count": 4,
  "in_progress_count": 0,
  "done_count": 0
}
```

### Tasks — CRUD

**POST /tasks** — create
```json
// Request
{ "title": "Fix scanner", "priority": "high", "project_id": 1 }
// Response 201
{ "id": 1, "title": "Fix scanner", "description": null, "priority": "high", "due_date": null, "status": "pending", "project_id": 1 }
// Response 422 if title is blank/whitespace-only, priority isn't low/medium/high, or project_id doesn't exist
```

**GET /tasks** — list
```json
// Response 200
[{ "id": 1, "title": "Fix scanner", "description": null, "priority": "high", "due_date": null, "status": "pending", "project_id": 1 }]
```

**GET /tasks/{id}** — get by id
```json
// Response 200 — same shape as above
// Response 404 if id doesn't exist
{ "detail": "task not found" }
```

**PUT /tasks/{id}** — update (all fields optional)
```json
// Request
{ "status": "in_progress" }
// Response 200 — full updated task
// Response 404 if id doesn't exist
```

**DELETE /tasks/{id}** — delete
```json
// Response 200
{ "detail": "task deleted", "id": 1 }
// Response 404 if id doesn't exist
```

### Tasks — sorted list & search (Section 2, algorithms engine)

**GET /tasks?sort=priority** (or `?sort=due_date`) — sorted with our own `insertion_sort`
```json
// Response 200 — tasks ordered low → medium → high by our insertion_sort,
// not the database's ORDER BY and not Python's built-in sort
[{ "id": 2, "title": "Restock shelves", "priority": "low", ... }, { "id": 1, "title": "Fix scanner", "priority": "high", ... }]
// Response 422 if sort isn't "priority" or "due_date"
```

**GET /tasks/search?title=\<exact title\>&algo=binary|linear** (default `binary`)
```json
// Response 200 — exact match, located via binary_search or linear_search
// over an in-memory index built from real DB rows
{ "id": 1, "title": "Fix scanner", "description": null, "priority": "high", "due_date": null, "status": "pending", "project_id": 1 }
// Response 404 if no task has that exact title
```

### AI Quick-Add (Section 3)

**POST /tasks/quick-add**
```json
// Request
{ "description": "Finish the report next Friday, it's urgent", "project_id": 1 }
// Response 201 — parsed by the deterministic mock (see Section 6 below) and persisted
{ "id": 3, "title": "Finish the report , it's", "description": null, "priority": "high", "due_date": "next friday", "status": "pending", "project_id": 1 }
// Response 422 if description is missing, the body is malformed, or project_id
// doesn't reference an existing project — no row is created in any of these cases
```

---

## 5. Algorithms: complexity & the sort-first tradeoff (Section 2)

**Time complexity**

| Function | Best case | Worst case |
|---|---|---|
| `insertion_sort` | O(n) — already-sorted input, one comparison per element | O(n²) — reverse-sorted input |
| `binary_search` | O(1) — target is the middle element | O(log n) |
| `linear_search` | O(1) — target is the first element | O(n) |

**Benchmark evidence** (full numbers in `backend/benchmark_results.md`, produced
by `benchmark.py` against real rows seeded by `seed.py`):

| Size | insertion_sort (best) | insertion_sort (random) | insertion_sort (worst) | binary_search (present) | linear_search (present) |
|---|---|---|---|---|---|
| 10 | 9 | 19 | 34 | 3 | 3 |
| 500 | 499 | 39,447 | 83,676 | 8 | 143 |
| 3,000 | 2,999 | 1,494,790 | 3,001,860 | 11 | 1,635 |

**Is sorting first worth it?** At 3,000 tasks, sorting from a random order costs
about 1.5 million comparisons — that's real, felt latency on every request if
it happened on every read. But TaskFlow's real usage pattern is read-heavy:
a pod glances at `GET /tasks?sort=priority` many times through a shift and
only adds or renames a task occasionally. The insertion sort itself isn't
cached between requests in this implementation, so as written every sorted
read re-pays the full O(n²) cost — at 500–3,000 tasks that's already
40k–1.5M comparisons per request, which is the real argument *for* caching a
sorted copy (or moving the sort behind an index) rather than re-sorting from
scratch on every GET once task counts climb past a few hundred. Search tells
the opposite story unambiguously: binary search stays in the single digits to
low teens even at 3,000 rows, while linear search scales linearly and is
already ~140x slower than binary search at 3,000 tasks — so paying the one-time
O(n log n) cost to keep the search index sorted is worth it even at the
current usage pattern, since the search endpoint is called far more often
than any single write invalidates it.

---

## 6. AI Quick-Add: prompting technique & mock rationale (Section 3)

*(≤300 words)*

The quick-add parser is modeled on **zero-shot** prompting rather than
few-shot or chain-of-thought. The system message states the extraction task
directly — pull `title`, `priority`, and `due_date_hint` out of one sentence —
without showing worked input/output pairs, and without asking the model to
reason step by step before answering. This fits the task's shape: extracting
three well-defined fields from a short sentence is a narrow, low-ambiguity
task, not one that benefits from multi-step reasoning or benefits enough from
examples to justify their token cost. Zero-shot keeps the prompt (and, on
the optional real-LLM path, the token count and cost) minimal, since every
extra example or reasoning trace is tokens spent on every single call to a
feature meant to be used dozens of times a day.

The tradeoff is reliability: zero-shot prompting is more sensitive to a
model choosing a different output format or drifting on edge cases (Is
"whenever" high or low urgency? What if both fire?) than few-shot prompting
would be. That's exactly why the required baseline is a **deterministic
rule-based mock**, not a real model call at all — it removes prompting
reliability from the critical path entirely for grading purposes. The mock's
ordered-keyword-match algorithm is effectively what a well-specified
zero-shot system prompt is asking a real model to approximate, made
exact and reproducible. The optional real-LLM path (behind `USE_REAL_LLM`)
reuses the same zero-shot system message, and falls back to the mock
automatically on any failure, so the same prompting choice governs both
paths without doubling maintenance.

### Five worked examples

Computed by running `mock_parse_task()` directly against the algorithm in `backend/ai_parser.py`.

| # | Input | Parsed output |
|---|---|---|
| 1 | `"Reboot the backup generator whenever, no rush"` | `{"title": "Reboot the backup generator , no rush", "priority": "low", "due_date_hint": null}` |
| 2 | `"URGENT: replace the cold-storage sensor today"` | `{"title": ": replace the cold-storage sensor", "priority": "high", "due_date_hint": "today"}` |
| 3 | `"Restock packing station next Tuesday"` | `{"title": "Restock packing station", "priority": "medium", "due_date_hint": "next tuesday"}` |
| 4 | `"Update the delivery bike maintenance log"` | `{"title": "Update the delivery bike maintenance log", "priority": "medium", "due_date_hint": null}` |
| 5 | `"low priority: relabel shelf bins sunday"` | `{"title": ": relabel shelf bins", "priority": "low", "due_date_hint": "sunday"}` |

(The four worked examples given directly in the assignment brief were also
verified bit-for-bit against this exact implementation before it was wired
into the endpoint — see the four `#` examples in the brief; running
`mock_parse_task()` on each of those descriptions reproduces the expected
`title`, `priority`, and `due_date_hint` exactly.)

---

## 7. Git workflow

This repository's commit history includes at least one feature branch
created, committed to at least twice, and merged back into `main` — visible via:
```bash
git log --graph --all --oneline
```