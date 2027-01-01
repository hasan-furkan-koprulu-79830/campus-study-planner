const courseForm = document.getElementById("course-form");
const coursesList = document.getElementById("courses-list");
const assignmentCourseSelect = document.getElementById("assignment-course");
const filterCourseSelect = document.getElementById("filter-course");

const assignmentForm = document.getElementById("assignment-form");
const assignmentsList = document.getElementById("assignments-list");
const formTitle = document.getElementById("form-title");
const cancelEditBtn = document.getElementById("cancel-edit-btn");
const submitBtn = document.getElementById("assignment-submit-btn");

const filterSearch = document.getElementById("filter-search");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");

let courses = [];

async function fetchJson(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error(err.detail || "Request failed");
  }
  return response.json();
}

async function loadStats() {
  const stats = await fetchJson("/api/stats");
  document.getElementById("stat-courses").textContent = stats.total_courses;
  document.getElementById("stat-total").textContent = stats.total_assignments;
  document.getElementById("stat-active").textContent = stats.todo + stats.in_progress;
  document.getElementById("stat-rate").textContent = `${stats.completion_rate}%`;
}

async function loadCourses() {
  courses = await fetchJson("/api/courses");
  renderCourses();
  populateCourseSelects();
}

function renderCourses() {
  coursesList.innerHTML = "";
  if (courses.length === 0) {
    coursesList.innerHTML = '<li class="empty-state">No courses added yet.</li>';
    return;
  }

  courses.forEach((course) => {
    const li = document.createElement("li");
    li.className = "course-item";
    li.innerHTML = `
      <div>
        <div class="course-code">${escapeHtml(course.code)}</div>
        <div class="course-name">${escapeHtml(course.name)}</div>
        <div class="course-meta">
          ${course.instructor ? escapeHtml(course.instructor) + " · " : ""}${course.assignment_count} assignment(s)
        </div>
      </div>
      <button class="btn btn-danger" onclick="deleteCourse(${course.id})">Delete</button>
    `;
    coursesList.appendChild(li);
  });
}

function populateCourseSelects() {
  const currentFilter = filterCourseSelect.value;
  const currentSelected = assignmentCourseSelect.value;

  assignmentCourseSelect.innerHTML = "";
  filterCourseSelect.innerHTML = '<option value="">All Courses</option>';

  courses.forEach((course) => {
    const label = `${course.code} - ${course.name}`;

    const opt1 = document.createElement("option");
    opt1.value = course.id;
    opt1.textContent = label;
    assignmentCourseSelect.appendChild(opt1);

    const opt2 = document.createElement("option");
    opt2.value = course.id;
    opt2.textContent = label;
    filterCourseSelect.appendChild(opt2);
  });

  if (currentSelected) assignmentCourseSelect.value = currentSelected;
  if (currentFilter) filterCourseSelect.value = currentFilter;
}

async function loadAssignments() {
  const params = new URLSearchParams();
  if (filterCourseSelect.value) params.append("course_id", filterCourseSelect.value);
  if (filterStatus.value) params.append("status", filterStatus.value);
  if (filterPriority.value) params.append("priority", filterPriority.value);
  if (filterSearch.value.trim()) params.append("search", filterSearch.value.trim());

  const queryString = params.toString();
  const url = queryString ? `/api/assignments?${queryString}` : "/api/assignments";
  const items = await fetchJson(url);
  renderAssignments(items);
}

function renderAssignments(items) {
  assignmentsList.innerHTML = "";
  if (items.length === 0) {
    assignmentsList.innerHTML = '<p class="empty-state">No assignments match your filters.</p>';
    return;
  }

  items.forEach((item) => {
    const card = document.createElement("div");
    card.className = `assignment-card status-${item.status}`;
    card.innerHTML = `
      <div class="assignment-top">
        <div class="assignment-title">${escapeHtml(item.title)}</div>
        <div class="assignment-actions">
          <select class="status-select" onchange="changeStatus(${item.id}, this.value)">
            <option value="todo" ${item.status === "todo" ? "selected" : ""}>To Do</option>
            <option value="in_progress" ${item.status === "in_progress" ? "selected" : ""}>In Progress</option>
            <option value="done" ${item.status === "done" ? "selected" : ""}>Done</option>
          </select>
          <button class="btn btn-secondary btn-small" onclick='startEdit(${JSON.stringify(item)})'>Edit</button>
          <button class="btn btn-danger" onclick="deleteAssignment(${item.id})">Delete</button>
        </div>
      </div>
      ${item.description ? `<p class="assignment-desc">${escapeHtml(item.description)}</p>` : ""}
      <div class="assignment-footer">
        <div class="badges">
          <span class="badge badge-course">${escapeHtml(item.course_code)}</span>
          <span class="badge badge-${item.priority}">${capitalize(item.priority)}</span>
          ${item.due_date ? `<span class="badge badge-due">Due: ${escapeHtml(item.due_date)}</span>` : ""}
        </div>
      </div>
    `;
    assignmentsList.appendChild(card);
  });
}

courseForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    code: document.getElementById("course-code").value,
    name: document.getElementById("course-name").value,
    instructor: document.getElementById("course-instructor").value,
  };
  await fetchJson("/api/courses", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  courseForm.reset();
  await refreshAll();
});

assignmentForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("assignment-id").value;
  const payload = {
    course_id: Number(assignmentCourseSelect.value),
    title: document.getElementById("assignment-title").value,
    description: document.getElementById("assignment-description").value,
    due_date: document.getElementById("assignment-due").value,
    priority: document.getElementById("assignment-priority").value,
    status: document.getElementById("assignment-status").value,
  };

  if (id) {
    await fetchJson(`/api/assignments/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  } else {
    await fetchJson("/api/assignments", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  }

  resetAssignmentForm();
  await refreshAll();
});

function startEdit(item) {
  document.getElementById("assignment-id").value = item.id;
  assignmentCourseSelect.value = item.course_id;
  document.getElementById("assignment-title").value = item.title;
  document.getElementById("assignment-description").value = item.description || "";
  document.getElementById("assignment-due").value = item.due_date || "";
  document.getElementById("assignment-priority").value = item.priority;
  document.getElementById("assignment-status").value = item.status;

  formTitle.textContent = "Edit Assignment";
  submitBtn.textContent = "Update Assignment";
  cancelEditBtn.classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetAssignmentForm() {
  assignmentForm.reset();
  document.getElementById("assignment-id").value = "";
  formTitle.textContent = "Add Assignment";
  submitBtn.textContent = "Save Assignment";
  cancelEditBtn.classList.add("hidden");
}

cancelEditBtn.addEventListener("click", resetAssignmentForm);

async function changeStatus(id, status) {
  await fetchJson(`/api/assignments/${id}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
  await refreshAll();
}

async function deleteCourse(id) {
  if (!confirm("Delete this course and all its assignments?")) return;
  await fetchJson(`/api/courses/${id}`, { method: "DELETE" });
  await refreshAll();
}

async function deleteAssignment(id) {
  if (!confirm("Delete this assignment?")) return;
  await fetchJson(`/api/assignments/${id}`, { method: "DELETE" });
  await refreshAll();
}

[filterCourseSelect, filterStatus, filterPriority].forEach((el) => {
  el.addEventListener("change", loadAssignments);
});
filterSearch.addEventListener("input", loadAssignments);

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

function capitalize(str) {
  return str ? str.charAt(0).toUpperCase() + str.slice(1) : "";
}

async function refreshAll() {
  await loadCourses();
  await loadAssignments();
  await loadStats();
}

refreshAll();
