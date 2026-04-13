# MARS IT FastAPI + JavaScript Project

## What is included
- `backend/`: FastAPI backend with user roles, groups, attendance, grades, homework, and coin reward logic.
- `frontend/`: plain JavaScript dashboard with admin, teacher, and student workflows.
- `backend/requirements.txt`: dependency list.
- `README.md`: use instructions and the ideal Claude prompt.

## Run locally
1. Install dependencies in your Python environment:
   ```bash
   python -m pip install -r backend/requirements.txt
   ```
2. Start FastAPI:
   ```bash
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
   ```
   Or run the helper script on Windows:
   ```bash
   run_backend.bat
   ```
3. Open `frontend/index.html` in your browser, or serve it to avoid local file restrictions:
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Or run the helper script on Windows:
   ```bash
   run_frontend.bat
   ```
   ```bash
   cd frontend
   python -m http.server 8080
   ```
   Then open `http://127.0.0.1:8080`.

## Sample accounts
- Admin: `admin@marsit.com` / `adminpass`
- Teacher: `teacher@marsit.com` / `teacherpass`
- Student: `student1@marsit.com` / `studentpass`

## Claude AI prompt
Use this prompt for Claude to generate a complete project plan and polished implementation details for the MARS IT backend + frontend.

```
I need a complete project plan and starter code for a MARS IT training center management system.

Backend:
- Use FastAPI
- Use SQLAlchemy + SQLite
- Use JWT auth with Pydantic validation
- Build RESTful endpoints for admin, teacher, and student
- Include models for users/roles, groups, attendance, grades, homework, submissions, and coin transactions
- Provide seed data with sample admin/teacher/student users

Frontend:
- Use plain JavaScript
- Use Fetch API to call backend endpoints
- Build responsive admin/teacher/student dashboards
- Design a clean UI with white/black base colors and blue hover buttons
- Provide interactive actions for attendance, grades, homework, coin awards, and profile views

Roles:
- Admin: CRUD students, CRUD groups, assign teachers, manage group membership
- Teacher: view groups, view students, record attendance, assign grades, manage homework, reward coins
- Student: view grades, attendance, assigned homework, submission status, and coin balance

Features:
- Teacher coin limit = students_in_group * 100
- Homework rewards and coin actions
- Professional dashboard style with modern UI hints
- Clear business logic descriptions
- Sample API endpoints and data schema

Deliver:
1. Project folder structure
2. Database schema
3. FastAPI backend structure with key endpoints
4. JavaScript frontend structure and UI page descriptions
5. Sample code snippets for backend and frontend
6. Style guideline for black/white UI and blue hover buttons
7. Explanation of coin rules and business logic
```
