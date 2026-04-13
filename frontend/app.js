const API_URL = "http://127.0.0.1:8000";
const loginSection = document.getElementById("loginSection");
const dashboardSection = document.getElementById("dashboardSection");
const dashboardCards = document.getElementById("dashboardCards");
const dashboardBody = document.getElementById("dashboardBody");
const logoutBtn = document.getElementById("logoutBtn");
const tokenKey = "marsit_token";

async function request(path, method = "GET", body) {
  const token = localStorage.getItem(tokenKey);
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw new Error(error.detail || res.statusText);
  }
  return res.json();
}

async function login(event) {
  event.preventDefault();
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;
  try {
    const data = await fetch(`${API_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({ username: email, password }),
    });
    if (!data.ok) throw new Error("Invalid login");
    const payload = await data.json();
    localStorage.setItem(tokenKey, payload.access_token);
    await loadDashboard();
  } catch (error) {
    alert(error.message);
  }
}

async function loadDashboard() {
  try {
    const user = await request("/users/me");
    loginSection.hidden = true;
    dashboardSection.hidden = false;
    logoutBtn.hidden = false;
    renderHeader(user);
    if (user.role === "admin") renderAdmin(user);
    if (user.role === "teacher") renderTeacher(user);
    if (user.role === "student") renderStudent(user);
  } catch (error) {
    logout();
  }
}

function renderHeader(user) {
  dashboardCards.innerHTML = `
    <div class="card">
      <h2>Welcome, ${user.full_name}</h2>
      <p>Role: ${user.role}</p>
      <p>Coin Balance: ${user.coin_balance}</p>
    </div>
    <div class="card">
      <h2>User Email</h2>
      <p>${user.email}</p>
    </div>
    <div class="card">
      <h2>Status</h2>
      <p>Active account ready for MARS IT</p>
    </div>
  `;
}

async function renderAdmin() {
  dashboardBody.innerHTML = `<div class="section-card"><h2>Loading admin dashboard...</h2></div>`;
  const groups = await request("/admin/groups");
  const teachers = await request("/users?role=teacher");
  const students = await request("/users?role=student");
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Admin Dashboard</h2>
      <p>Manage students, groups, and teacher assignments.</p>
      <button class="card-action" onclick="showAdminForms()">Open Admin Controls</button>
    </div>
    <div class="section-card">
      <h2>Groups</h2>
      ${groups.length ? generateGroupTable(groups) : "<p>No groups yet.</p>"}
    </div>
    <div class="section-card">
      <h2>Students</h2>
      ${students.length ? generateUserList(students) : "<p>No students yet.</p>"}
    </div>
  `;
}

function generateGroupTable(groups) {
  return `<table class="table"><thead><tr><th>Name</th><th>Teacher</th><th>Description</th></tr></thead><tbody>${groups.map(group => `
    <tr><td>${group.name}</td><td>${group.teacher_id || "Unassigned"}</td><td>${group.description || "-"}</td></tr>`).join("")}
    </tbody></table>`;
}

function generateUserList(users) {
  return `<ul class="card-list">${users.map(user => `<li class="card-list-item"><span>${user.full_name}</span><span>${user.email}</span></li>`).join("")}</ul>`;
}

async function showAdminForms() {
  const teachers = await request("/users?role=teacher");
  const students = await request("/users?role=student");
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Create Group</h2>
      <div class="form-row">
        <input id="groupName" placeholder="Group name" />
        <input id="groupDescription" placeholder="Description" />
        <select id="groupTeacher" class="select-full">
          <option value="">Select teacher</option>
          ${teachers.map(t => `<option value="${t.id}">${t.full_name}</option>`).join("")}
        </select>
      </div>
      <button class="card-action" onclick="createGroup()">Create Group</button>
    </div>
    <div class="section-card">
      <h2>Assign Student to Group</h2>
      <div class="form-row">
        <select id="assignStudent" class="select-full">
          <option value="">Select student</option>
          ${students.map(s => `<option value="${s.id}">${s.full_name}</option>`).join("")}
        </select>
        <input id="assignGroupId" placeholder="Group ID" type="number" />
      </div>
      <button class="card-action" onclick="assignStudent()">Assign Student</button>
    </div>
  `;
}

async function createGroup() {
  const name = document.getElementById("groupName").value;
  const description = document.getElementById("groupDescription").value;
  const teacher_id = Number(document.getElementById("groupTeacher").value) || null;
  await request("/admin/groups", "POST", { name, description, teacher_id });
  alert("Group created successfully");
  renderAdmin();
}

async function assignStudent() {
  const student_id = Number(document.getElementById("assignStudent").value);
  const group_id = Number(document.getElementById("assignGroupId").value);
  if (!student_id || !group_id) {
    return alert("Fill both values");
  }
  await request(`/admin/groups/${group_id}/add-student`, "POST", { student_id });
  alert("Student assigned to group");
}

async function renderTeacher() {
  dashboardBody.innerHTML = `<div class="section-card"><h2>Loading teacher dashboard...</h2></div>`;
  const groups = await request("/teacher/groups");
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Teacher Dashboard</h2>
      <p>View your groups and manage attendance, grades, homework and coin rewards.</p>
    </div>
    <div class="section-card">
      <h2>Your Groups</h2>
      ${groups.length ? groups.map(group => `<div class="card"><h3>${group.name}</h3><p>${group.description || "No description."}</p><button class="card-action" onclick="loadGroup(${group.id})">Open Group</button></div>`).join("") : "<p>No groups assigned.</p>"}
    </div>
  `;
}

async function loadGroup(groupId) {
  const students = await request(`/teacher/groups/${groupId}/students`);
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Group ${groupId}</h2>
      <p>Students: ${students.length}</p>
      ${students.length ? `<table class="table"><thead><tr><th>Name</th><th>Email</th></tr></thead><tbody>${students.map(student => `<tr><td>${student.full_name}</td><td>${student.email}</td></tr>`).join("")}</tbody></table>` : "<p>No students yet.</p>"}
      <button class="card-action" onclick="showTeacherForms(${groupId})">Manage Group</button>
    </div>
  `;
}

function showTeacherForms(groupId) {
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Attendance</h2>
      <div class="form-row">
        <input id="attendanceStudent" placeholder="Student ID" type="number" />
        <select id="attendancePresent" class="select-full"><option value="true">Present</option><option value="false">Absent</option></select>
      </div>
      <button class="card-action" onclick="recordAttendance(${groupId})">Submit Attendance</button>
    </div>
    <div class="section-card">
      <h2>Assign Grade</h2>
      <div class="form-row">
        <input id="gradeStudent" placeholder="Student ID" type="number" />
        <input id="gradeScore" placeholder="Score" type="number" />
        <textarea id="gradeNote" rows="2" placeholder="Note" class="select-full"></textarea>
      </div>
      <button class="card-action" onclick="recordGrade(${groupId})">Save Grade</button>
    </div>
    <div class="section-card">
      <h2>Assign Coin</h2>
      <div class="form-row">
        <input id="coinStudent" placeholder="Student ID" type="number" />
        <input id="coinAmount" placeholder="Amount" type="number" />
        <input id="coinReason" placeholder="Reason" />
      </div>
      <button class="card-action" onclick="giveCoins(${groupId})">Give Coin</button>
    </div>
    <div class="section-card">
      <h2>Create Homework</h2>
      <div class="form-row">
        <input id="homeworkTitle" placeholder="Title" />
        <input id="homeworkDue" placeholder="Due date" />
        <textarea id="homeworkDesc" rows="3" class="select-full" placeholder="Description"></textarea>
      </div>
      <button class="card-action" onclick="createHomework(${groupId})">Create Homework</button>
    </div>
  `;
}

async function recordAttendance(groupId) {
  const student_id = Number(document.getElementById("attendanceStudent").value);
  const present = document.getElementById("attendancePresent").value === "true";
  await request(`/teacher/groups/${groupId}/attendance`, "POST", { student_id, group_id: groupId, present });
  alert("Attendance recorded.");
}

async function recordGrade(groupId) {
  const student_id = Number(document.getElementById("gradeStudent").value);
  const score = Number(document.getElementById("gradeScore").value);
  const note = document.getElementById("gradeNote").value;
  await request(`/teacher/groups/${groupId}/grades`, "POST", { student_id, group_id: groupId, score, note });
  alert("Grade saved.");
}

async function giveCoins(groupId) {
  const student_id = Number(document.getElementById("coinStudent").value);
  const amount = Number(document.getElementById("coinAmount").value);
  const reason = document.getElementById("coinReason").value;
  await request(`/teacher/groups/${groupId}/coin`, "POST", { student_id, group_id: groupId, amount, reason });
  alert("Coin assigned.");
}

async function createHomework(groupId) {
  const title = document.getElementById("homeworkTitle").value;
  const due_date = document.getElementById("homeworkDue").value;
  const description = document.getElementById("homeworkDesc").value;
  await request(`/teacher/groups/${groupId}/homeworks`, "POST", { group_id: groupId, title, description, due_date });
  alert("Homework created.");
}

async function renderStudent() {
  dashboardBody.innerHTML = `<div class="section-card"><h2>Loading student dashboard...</h2></div>`;
  const profile = await request("/student/profile");
  const homeworks = await request("/student/homeworks");
  dashboardBody.innerHTML = `
    <div class="section-card">
      <h2>Student Dashboard</h2>
      <p>View your grades, attendance, homework tasks and coin balance.</p>
    </div>
    <div class="section-card">
      <h2>Attendance record</h2>
      ${profile.attendances.length ? `<table class="table"><thead><tr><th>Date</th><th>Status</th></tr></thead><tbody>${profile.attendances.map(item => `<tr><td>${new Date(item.date).toLocaleDateString()}</td><td>${item.present ? "Present" : "Absent"}</td></tr>`).join("")}</tbody></table>` : "<p>No attendance data yet.</p>"}
    </div>
    <div class="section-card">
      <h2>Grades</h2>
      ${profile.grades.length ? `<table class="table"><thead><tr><th>Score</th><th>Note</th></tr></thead><tbody>${profile.grades.map(item => `<tr><td>${item.score}</td><td>${item.note || "-"}</td></tr>`).join("")}</tbody></table>` : "<p>No grades recorded.</p>"}
    </div>
    <div class="section-card">
      <h2>Homework</h2>
      ${homeworks.length ? `<table class="table"><thead><tr><th>Title</th><th>Due</th></tr></thead><tbody>${homeworks.map(item => `<tr><td>${item.title}</td><td>${item.due_date || "No due date"}</td></tr>`).join("")}</tbody></table>` : "<p>No homework assigned.</p>"}
    </div>
  `;
}

function logout() {
  localStorage.removeItem(tokenKey);
  loginSection.hidden = false;
  dashboardSection.hidden = true;
  logoutBtn.hidden = true;
}

document.getElementById("loginForm").addEventListener("submit", login);
logoutBtn.addEventListener("click", logout);
window.addEventListener("DOMContentLoaded", loadDashboard);
