const API = "/api/students";
const formPanel = document.getElementById("form-panel");
const studentForm = document.getElementById("student-form");
const tableBody = document.getElementById("student-table-body");
const searchInput = document.getElementById("search-input");
const toast = document.getElementById("toast");
let students = [];
let toastTimer;

function showToast(message, isError = false) {
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}

async function request(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
  });
  const data = response.status === 204 ? {} : await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}

function initials(name) {
  return name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase();
}

function makeCell(text, className = "") {
  const cell = document.createElement("td");
  cell.textContent = text;
  if (className) cell.className = className;
  return cell;
}

function renderStudents() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = students.filter(student =>
    [student.name, student.email, student.course].some(value => value.toLowerCase().includes(query))
  );

  tableBody.replaceChildren();
  if (!filtered.length) {
    const row = document.createElement("tr");
    const cell = makeCell(query ? "No matching students found." : "No students yet. Add your first student above.", "empty-cell");
    cell.colSpan = 4;
    row.append(cell);
    tableBody.append(row);
  } else {
    filtered.forEach(student => {
      const row = document.createElement("tr");
      const studentCell = document.createElement("td");
      const studentInfo = document.createElement("div");
      studentInfo.className = "student-cell";
      const avatar = document.createElement("span");
      avatar.className = "student-avatar";
      avatar.textContent = initials(student.name);
      const name = document.createElement("span");
      name.textContent = student.name;
      studentInfo.append(avatar, name);
      studentCell.append(studentInfo);

      const emailCell = makeCell(student.email, "email-cell");
      const courseCell = document.createElement("td");
      const tag = document.createElement("span");
      tag.className = "course-tag";
      tag.textContent = student.course;
      courseCell.append(tag);

      const actionsCell = document.createElement("td");
      const actions = document.createElement("div");
      actions.className = "row-actions";
      const editButton = document.createElement("button");
      editButton.type = "button";
      editButton.className = "action-button";
      editButton.dataset.action = "edit";
      editButton.dataset.id = student.id;
      editButton.textContent = "Edit";
      const deleteButton = document.createElement("button");
      deleteButton.type = "button";
      deleteButton.className = "action-button delete";
      deleteButton.dataset.action = "delete";
      deleteButton.dataset.id = student.id;
      deleteButton.textContent = "Delete";
      actions.append(editButton, deleteButton);
      actionsCell.append(actions);
      row.append(studentCell, emailCell, courseCell, actionsCell);
      tableBody.append(row);
    });
  }

  document.getElementById("total-students").textContent = students.length;
  document.getElementById("total-courses").textContent = new Set(students.map(s => s.course.toLowerCase())).size;
  document.getElementById("record-count").textContent = `${filtered.length} ${filtered.length === 1 ? "record" : "records"}`;
  document.getElementById("table-summary").textContent = `Showing ${filtered.length} of ${students.length} student records`;
}

async function loadStudents() {
  try {
    students = await request(API);
    renderStudents();
  } catch (error) {
    tableBody.replaceChildren();
    const row = document.createElement("tr");
    const cell = makeCell("Could not load records. Check that the API and database are running.", "empty-cell");
    cell.colSpan = 4;
    row.append(cell);
    tableBody.append(row);
    showToast(error.message, true);
  }
}

function openForm(student = null) {
  formPanel.hidden = false;
  document.getElementById("form-title").textContent = student ? "Update student" : "Add a student";
  document.getElementById("save-student").textContent = student ? "Update student" : "Save student";
  document.getElementById("student-id").value = student ? student.id : "";
  document.getElementById("student-name").value = student ? student.name : "";
  document.getElementById("student-email").value = student ? student.email : "";
  document.getElementById("student-course").value = student ? student.course : "";
  document.getElementById("student-name").focus();
}

function closeForm() {
  studentForm.reset();
  document.getElementById("student-id").value = "";
  formPanel.hidden = true;
}

document.getElementById("add-student-top").addEventListener("click", () => openForm());
document.getElementById("close-form").addEventListener("click", closeForm);
document.getElementById("cancel-form").addEventListener("click", closeForm);
searchInput.addEventListener("input", renderStudents);

studentForm.addEventListener("submit", async event => {
  event.preventDefault();
  const id = document.getElementById("student-id").value;
  const payload = {
    name: document.getElementById("student-name").value.trim(),
    email: document.getElementById("student-email").value.trim(),
    course: document.getElementById("student-course").value.trim(),
  };
  const saveButton = document.getElementById("save-student");
  saveButton.disabled = true;
  try {
    await request(id ? `${API}/${id}` : API, {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    closeForm();
    await loadStudents();
    showToast(id ? "Student updated successfully." : "Student added successfully.");
  } catch (error) {
    showToast(error.message, true);
  } finally {
    saveButton.disabled = false;
  }
});

tableBody.addEventListener("click", async event => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const student = students.find(item => String(item.id) === button.dataset.id);
  if (!student) return;

  if (button.dataset.action === "edit") {
    openForm(student);
    return;
  }

  if (button.dataset.action === "delete" && window.confirm(`Delete ${student.name}?`)) {
    try {
      await request(`${API}/${student.id}`, { method: "DELETE" });
      await loadStudents();
      showToast("Student deleted successfully.");
    } catch (error) {
      showToast(error.message, true);
    }
  }
});

loadStudents();
