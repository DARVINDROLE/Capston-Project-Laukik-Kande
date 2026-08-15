/* =====================================================================
   TaskFlow dashboard logic
   - Talks to the real Section 1 backend over the Fetch API (no mock
     data layer anywhere).
   - Renders the task list with document.createElement/appendChild,
     using textContent for anything that came from user input.
   - Caches the task list in localStorage so the page never shows a
     blank list while the live request is in flight.
   ===================================================================== */

const API_BASE = "http://127.0.0.1:8000";
const CACHE_KEY = "taskflow_tasks_cache";

const state = {
  tasks: [],
  projects: [],
  editingTaskId: null,
};

// -----------------------------------------------------------------------
// DOM references
// -----------------------------------------------------------------------
const form = document.getElementById("add-task-form");
const titleInput = document.getElementById("task-title");
const titleError = document.getElementById("task-title-error");
const dueDateInput = document.getElementById("task-due-date");
const priorityInput = document.getElementById("task-priority");
const projectSelect = document.getElementById("task-project");
const taskListEl = document.getElementById("task-list");
const emptyStateEl = document.getElementById("empty-state");
const statusEl = document.getElementById("console-status");
const connIndicator = document.getElementById("conn-indicator");

// -----------------------------------------------------------------------
// localStorage cache helpers (Section 1, Task 14)
// -----------------------------------------------------------------------
function cacheTasks(tasks) {
  try {
    localStorage.setItem(CACHE_KEY, JSON.stringify(tasks));
  } catch (err) {
    console.warn("Could not write task cache:", err);
  }
}

function readCachedTasks() {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch (err) {
    console.warn("Could not read task cache:", err);
    return [];
  }
}

// -----------------------------------------------------------------------
// Rendering — built entirely with createElement/appendChild, never
// innerHTML for user-provided values (Section 1, Task 11).
// -----------------------------------------------------------------------
function priorityLabel(priority) {
  return priority.charAt(0).toUpperCase() + priority.slice(1);
}

function projectLabel(projectId) {
  const project = state.projects.find((p) => p.id === projectId);
  return project ? project.name : `Project ${projectId}`;
}

function renderTaskList() {
  taskListEl.textContent = ""; // clear without innerHTML string-building

  if (state.tasks.length === 0) {
    emptyStateEl.hidden = false;
    return;
  }
  emptyStateEl.hidden = true;

  for (const task of state.tasks) {
    taskListEl.appendChild(
      task.id === state.editingTaskId ? buildEditRow(task) : buildTaskRow(task)
    );
  }
}

function buildTaskRow(task) {
  const item = document.createElement("article");
  item.className = "task-item";
  item.dataset.taskId = String(task.id);

  const bar = document.createElement("div");
  bar.className = `task-item__bar task-item__bar--${task.priority}`;
  item.appendChild(bar);

  const idEl = document.createElement("span");
  idEl.className = "task-item__id";
  idEl.textContent = `#T-${String(task.id).padStart(3, "0")}`;
  item.appendChild(idEl);

  const body = document.createElement("div");
  body.className = "task-item__body";

  const titleEl = document.createElement("div");
  titleEl.className = "task-item__title" + (task.status === "done" ? " done" : "");
  titleEl.textContent = task.title; // textContent, never innerHTML
  body.appendChild(titleEl);

  const meta = document.createElement("div");
  meta.className = "task-item__meta";

  const projectTag = document.createElement("span");
  projectTag.textContent = projectLabel(task.project_id);
  meta.appendChild(projectTag);

  if (task.due_date) {
    const dueTag = document.createElement("span");
    dueTag.className = "task-item__due";
    dueTag.textContent = task.due_date;
    meta.appendChild(dueTag);
  }
  body.appendChild(meta);
  item.appendChild(body);

  const pill = document.createElement("span");
  pill.className = `priority-pill priority-pill--${task.priority}`;
  pill.textContent = priorityLabel(task.priority);
  item.appendChild(pill);

  const statusBtn = document.createElement("button");
  statusBtn.type = "button";
  statusBtn.className = "status-toggle";
  statusBtn.textContent = task.status.replace("_", " ");
  statusBtn.title = "Click to advance status";
  statusBtn.addEventListener("click", () => cycleStatus(task));
  item.appendChild(statusBtn);

  const actions = document.createElement("div");
  actions.className = "task-item__actions";

  const editBtn = document.createElement("button");
  editBtn.type = "button";
  editBtn.className = "btn btn--ghost";
  editBtn.textContent = "Edit";
  editBtn.addEventListener("click", () => {
    state.editingTaskId = task.id;
    renderTaskList();
  });
  actions.appendChild(editBtn);

  const deleteBtn = document.createElement("button");
  deleteBtn.type = "button";
  deleteBtn.className = "btn btn--danger";
  deleteBtn.textContent = "Delete";
  deleteBtn.addEventListener("click", () => deleteTask(task.id));
  actions.appendChild(deleteBtn);

  item.appendChild(actions);
  return item;
}

function buildEditRow(task) {
  const item = document.createElement("article");
  item.className = "task-item editing";
  item.dataset.taskId = String(task.id);

  const bar = document.createElement("div");
  bar.className = `task-item__bar task-item__bar--${task.priority}`;
  item.appendChild(bar);

  const editForm = document.createElement("form");
  editForm.className = "task-item__edit-form";

  const titleField = document.createElement("div");
  titleField.className = "field field--grow";
  const titleLbl = document.createElement("label");
  titleLbl.textContent = "Title";
  const titleFld = document.createElement("input");
  titleFld.type = "text";
  titleFld.value = task.title;
  titleField.append(titleLbl, titleFld);

  const dueField = document.createElement("div");
  dueField.className = "field";
  const dueLbl = document.createElement("label");
  dueLbl.textContent = "Due";
  const dueFld = document.createElement("input");
  dueFld.type = "text";
  dueFld.value = task.due_date || "";
  dueField.append(dueLbl, dueFld);

  const prioField = document.createElement("div");
  prioField.className = "field";
  const prioLbl = document.createElement("label");
  prioLbl.textContent = "Priority";
  const prioFld = document.createElement("select");
  ["low", "medium", "high"].forEach((p) => {
    const opt = document.createElement("option");
    opt.value = p;
    opt.textContent = priorityLabel(p);
    if (p === task.priority) opt.selected = true;
    prioFld.appendChild(opt);
  });
  prioField.append(prioLbl, prioFld);

  const saveBtn = document.createElement("button");
  saveBtn.type = "submit";
  saveBtn.className = "btn btn--primary btn--small";
  saveBtn.textContent = "Save";

  const cancelBtn = document.createElement("button");
  cancelBtn.type = "button";
  cancelBtn.className = "btn btn--ghost btn--small";
  cancelBtn.textContent = "Cancel";
  cancelBtn.addEventListener("click", () => {
    state.editingTaskId = null;
    renderTaskList();
  });

  editForm.append(titleField, dueField, prioField, saveBtn, cancelBtn);

  editForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const newTitle = titleFld.value.trim();
    if (!newTitle) {
      titleFld.classList.add("invalid");
      titleFld.focus();
      return;
    }
    saveTaskEdit(task.id, {
      title: newTitle,
      due_date: dueFld.value.trim() || null,
      priority: prioFld.value,
    });
  });

  item.appendChild(editForm);
  return item;
}

// -----------------------------------------------------------------------
// Backend calls (Fetch API) — CRUD wiring (Section 1, integration)
// -----------------------------------------------------------------------
async function fetchProjects() {
  const res = await fetch(`${API_BASE}/projects`);
  if (!res.ok) throw new Error(`GET /projects failed: ${res.status}`);
  state.projects = await res.json();
  renderProjectOptions();
}

function renderProjectOptions() {
  projectSelect.textContent = "";
  for (const project of state.projects) {
    const opt = document.createElement("option");
    opt.value = String(project.id);
    opt.textContent = project.name;
    projectSelect.appendChild(opt);
  }
}

async function fetchTasks() {
  const res = await fetch(`${API_BASE}/tasks`);
  if (!res.ok) throw new Error(`GET /tasks failed: ${res.status}`);
  state.tasks = await res.json();
  cacheTasks(state.tasks);
  renderTaskList();
}

async function createTask(payload) {
  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new Error(detail.detail ? JSON.stringify(detail.detail) : `POST /tasks failed: ${res.status}`);
  }
  const created = await res.json();
  state.tasks.push(created);
  cacheTasks(state.tasks);
  renderTaskList();
}

async function saveTaskEdit(taskId, updates) {
  const res = await fetch(`${API_BASE}/tasks/${taskId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(updates),
  });
  if (!res.ok) {
    console.error("Update failed", await res.text());
    return;
  }
  const updated = await res.json();
  state.tasks = state.tasks.map((t) => (t.id === taskId ? updated : t));
  state.editingTaskId = null;
  cacheTasks(state.tasks);
  renderTaskList();
}

async function cycleStatus(task) {
  const order = ["pending", "in_progress", "done"];
  const next = order[(order.indexOf(task.status) + 1) % order.length];
  await saveTaskEdit(task.id, { status: next });
}

async function deleteTask(taskId) {
  const res = await fetch(`${API_BASE}/tasks/${taskId}`, { method: "DELETE" });
  if (!res.ok && res.status !== 404) {
    console.error("Delete failed", await res.text());
    return;
  }
  state.tasks = state.tasks.filter((t) => t.id !== taskId);
  cacheTasks(state.tasks);
  renderTaskList();
}

// -----------------------------------------------------------------------
// Add-task form: validation + submit (Section 1, Tasks 12 & 13)
// -----------------------------------------------------------------------
function showTitleError(message) {
  titleError.textContent = message;
  titleError.classList.add("visible");
  titleInput.classList.add("invalid");
}

function clearTitleError() {
  titleError.textContent = "";
  titleError.classList.remove("visible");
  titleInput.classList.remove("invalid");
}

titleInput.addEventListener("input", () => {
  if (titleInput.value.trim()) clearTitleError();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault(); // never a full page reload

  const title = titleInput.value.trim();
  if (!title) {
    showTitleError("Give the task a title before dispatching it.");
    return;
  }
  clearTitleError();

  const payload = {
    title,
    due_date: dueDateInput.value.trim() || null,
    priority: priorityInput.value,
    project_id: Number(projectSelect.value),
  };

  try {
    await createTask(payload);
    form.reset();
    priorityInput.value = "medium";
  } catch (err) {
    console.error(err);
    showTitleError("Could not reach the backend — check the server is running.");
  }
});

// -----------------------------------------------------------------------
// Startup: render cached tasks immediately, then reconcile with the
// live backend once the fetch resolves (Section 1, Task 14).
// -----------------------------------------------------------------------
async function init() {
  state.tasks = readCachedTasks();
  renderTaskList();
  statusEl.textContent = state.tasks.length
    ? `Showing ${state.tasks.length} cached task(s) — syncing with server…`
    : "Syncing with server…";

  try {
    await fetchProjects();
    await fetchTasks();
    statusEl.textContent = `${state.tasks.length} task(s) — live`;
    connIndicator.textContent = "live";
    connIndicator.className = "conn-indicator conn-indicator--live";
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Showing cached tasks — backend unreachable";
    connIndicator.textContent = "offline";
    connIndicator.className = "conn-indicator conn-indicator--offline";
  }
}

init();