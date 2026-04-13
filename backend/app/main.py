import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from . import models, schemas, crud, auth
from .database import engine, get_db, SessionLocal

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="MARS IT Backend")

frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "frontend"))
app.mount("/frontend", StaticFiles(directory=frontend_dir, html=True), name="frontend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:8000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return RedirectResponse(url="/frontend/")

@app.post("/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = auth.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    access_token = auth.create_access_token(data={"sub": user.email, "role": user.role.value})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/auth/register", response_model=schemas.UserRead)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    hashed = auth.get_password_hash(user.password)
    return crud.create_user(db, user, hashed)

@app.get("/users/me", response_model=schemas.UserRead)
def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

@app.get("/users", response_model=list[schemas.UserRead])
def list_users(role: str = None, db: Session = Depends(get_db), current_user: models.User = Depends(auth.get_current_user)):
    if current_user.role != models.RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Access denied")
    if role:
        return crud.get_users_by_role(db, role)
    return db.query(models.User).all()

async def get_admin_user(current_user: models.User = Depends(auth.get_current_user)):
    return await auth.require_role(models.RoleEnum.admin.value, current_user)

async def get_teacher_user(current_user: models.User = Depends(auth.get_current_user)):
    return await auth.require_role(models.RoleEnum.teacher.value, current_user)

async def get_student_user(current_user: models.User = Depends(auth.get_current_user)):
    return await auth.require_role(models.RoleEnum.student.value, current_user)

@app.post("/admin/students", response_model=schemas.UserRead)
def create_student(student: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_admin_user)):
    if student.role != schemas.RoleEnum.student:
        raise HTTPException(status_code=400, detail="Role must be student for this endpoint")
    hashed = auth.get_password_hash(student.password)
    return crud.create_user(db, student, hashed)

@app.post("/admin/groups", response_model=schemas.GroupRead)
def create_group(group: schemas.GroupCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_admin_user)):
    return crud.create_group(db, group)

@app.get("/admin/groups", response_model=list[schemas.GroupRead])
def get_groups(db: Session = Depends(get_db), current_user: models.User = Depends(get_admin_user)):
    return crud.get_groups(db)

@app.post("/admin/groups/{group_id}/add-student")
def assign_student_to_group(group_id: int, student_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(lambda: auth.require_role(models.RoleEnum.admin.value))):
    group = crud.get_group(db, group_id)
    student = crud.get_user(db, student_id)
    if not group or not student or student.role != models.RoleEnum.student:
        raise HTTPException(status_code=404, detail="Group or student not found")
    return crud.add_student_to_group(db, student_id, group_id)

@app.post("/admin/groups/{group_id}/assign-teacher")
def assign_teacher_to_group(group_id: int, teacher_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(lambda: auth.require_role(models.RoleEnum.admin.value))):
    group = crud.get_group(db, group_id)
    teacher = crud.get_user(db, teacher_id)
    if not group or not teacher or teacher.role != models.RoleEnum.teacher:
        raise HTTPException(status_code=404, detail="Group or teacher not found")
    group.teacher_id = teacher.id
    db.commit()
    db.refresh(group)
    return group

@app.get("/teacher/groups")
def teacher_groups(db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    return current_user.teacher_groups

@app.get("/teacher/groups/{group_id}/students")
def teacher_group_students(group_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    group = crud.get_group(db, group_id)
    if not group or group.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return crud.get_group_students(db, group_id)

@app.post("/teacher/groups/{group_id}/attendance", response_model=schemas.AttendanceRead)
def teacher_attendance(group_id: int, attendance: schemas.AttendanceBase, db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    if attendance.group_id != group_id:
        raise HTTPException(status_code=400, detail="Group mismatch")
    return crud.record_attendance(db, attendance)

@app.post("/teacher/groups/{group_id}/grades", response_model=schemas.GradeRead)
def teacher_grade(group_id: int, grade: schemas.GradeBase, db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    if grade.group_id != group_id:
        raise HTTPException(status_code=400, detail="Group mismatch")
    return crud.record_grade(db, grade)

@app.post("/teacher/groups/{group_id}/homeworks", response_model=schemas.HomeworkRead)
def teacher_homework(group_id: int, homework: schemas.HomeworkBase, db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    if homework.group_id != group_id:
        raise HTTPException(status_code=400, detail="Group mismatch")
    return crud.create_homework(db, homework)

@app.post("/teacher/groups/{group_id}/coin", response_model=schemas.CoinAction)
def teacher_coin(group_id: int, action: schemas.CoinAction, db: Session = Depends(get_db), current_user: models.User = Depends(get_teacher_user)):
    if action.group_id != group_id:
        raise HTTPException(status_code=400, detail="Group mismatch")
    try:
        tx = crud.give_coin(db, action)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return tx

@app.get("/student/profile")
def student_profile(db: Session = Depends(get_db), current_user: models.User = Depends(get_student_user)):
    profile = crud.get_student_profile(db, current_user.id)
    return profile

@app.get("/student/homeworks", response_model=list[schemas.HomeworkRead])
def student_homeworks(db: Session = Depends(get_db), current_user: models.User = Depends(get_student_user)):
    memberships = db.query(models.StudentGroup).filter(models.StudentGroup.student_id == current_user.id).all()
    homework_list = []
    for membership in memberships:
        homework_list.extend(crud.get_homeworks_for_group(db, membership.group_id))
    return homework_list

@app.post("/student/submissions", response_model=schemas.SubmissionRead)
def submit_homework(submission: schemas.HomeworkSubmission, db: Session = Depends(get_db), current_user: models.User = Depends(get_student_user)):
    if submission.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only submit your own homework")
    return crud.submit_homework(db, submission)

@app.on_event("startup")
def startup_data():
    db = SessionLocal()
    try:
        admin = db.query(models.User).filter(models.User.role == models.RoleEnum.admin).first()
        if not admin:
            from .auth import get_password_hash
            admin_user = schemas.UserCreate(email="admin@marsit.com", full_name="Admin User", role=schemas.RoleEnum.admin, password="adminpass")
            teacher_user = schemas.UserCreate(email="teacher@marsit.com", full_name="Teacher One", role=schemas.RoleEnum.teacher, password="teacherpass")
            student1 = schemas.UserCreate(email="student1@marsit.com", full_name="Student One", role=schemas.RoleEnum.student, password="studentpass")
            student2 = schemas.UserCreate(email="student2@marsit.com", full_name="Student Two", role=schemas.RoleEnum.student, password="studentpass")
            crud.create_user(db, admin_user, get_password_hash(admin_user.password))
            crud.create_user(db, teacher_user, get_password_hash(teacher_user.password))
            crud.create_user(db, student1, get_password_hash(student1.password))
            crud.create_user(db, student2, get_password_hash(student2.password))
            group = crud.create_group(db, schemas.GroupCreate(name="Beginner Web", description="Frontend, backend, design basics", teacher_id=2))
            crud.add_student_to_group(db, 3, group.id)
            crud.add_student_to_group(db, 4, group.id)
            crud.create_homework(db, schemas.HomeworkBase(group_id=group.id, title="HTML + CSS", description="Create a landing page using white/black/blue style.", due_date="2026-04-25"))
    finally:
        db.close()
