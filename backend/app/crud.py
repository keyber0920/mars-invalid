from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas

# User helpers

def create_user(db: Session, user: schemas.UserCreate, hashed_password: str):
    db_user = models.User(
        email=user.email,
        full_name=user.full_name,
        hashed_password=hashed_password,
        role=user.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_users_by_role(db: Session, role: str):
    return db.query(models.User).filter(models.User.role == role).all()

# Group helpers

def create_group(db: Session, group: schemas.GroupCreate):
    db_group = models.Group(name=group.name, description=group.description, teacher_id=group.teacher_id)
    db.add(db_group)
    db.commit()
    db.refresh(db_group)
    return db_group

def get_groups(db: Session):
    return db.query(models.Group).all()

def get_group(db: Session, group_id: int):
    return db.query(models.Group).filter(models.Group.id == group_id).first()

# Membership helpers

def add_student_to_group(db: Session, student_id: int, group_id: int):
    membership = models.StudentGroup(student_id=student_id, group_id=group_id)
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership

def get_group_students(db: Session, group_id: int):
    return db.query(models.User).join(models.StudentGroup).filter(models.StudentGroup.group_id == group_id).all()

# Attendance and grades

def record_attendance(db: Session, attendance: schemas.AttendanceBase):
    record = models.Attendance(**attendance.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def record_grade(db: Session, grade: schemas.GradeBase):
    record = models.Grade(**grade.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

# Homework and submissions

def create_homework(db: Session, homework: schemas.HomeworkBase):
    record = models.Homework(**homework.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def get_homeworks_for_group(db: Session, group_id: int):
    return db.query(models.Homework).filter(models.Homework.group_id == group_id).all()

def submit_homework(db: Session, submission: schemas.HomeworkSubmission):
    record = models.Submission(**submission.dict())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

# Coin logic

def get_group_coin_limit(db: Session, group_id: int):
    student_count = db.query(func.count(models.StudentGroup.id)).filter(models.StudentGroup.group_id == group_id).scalar()
    return student_count * 100

def get_group_coins_spent(db: Session, group_id: int):
    return db.query(func.coalesce(func.sum(models.CoinTransaction.amount), 0)).filter(models.CoinTransaction.group_id == group_id).scalar()

def give_coin(db: Session, action: schemas.CoinAction):
    limit = get_group_coin_limit(db, action.group_id)
    spent = get_group_coins_spent(db, action.group_id)
    if spent + action.amount > limit:
        raise ValueError(f"Coin limit exceeded for this group. Limit {limit}, already used {spent}.")
    tx = models.CoinTransaction(**action.dict())
    db.add(tx)
    student = db.query(models.User).filter(models.User.id == action.student_id).first()
    if student:
        student.coin_balance += action.amount
    db.commit()
    db.refresh(tx)
    return tx

# Dashboard helpers

def get_student_profile(db: Session, student_id: int):
    student = get_user(db, student_id)
    if not student:
        return None
    attendances = db.query(models.Attendance).filter(models.Attendance.student_id == student_id).all()
    grades = db.query(models.Grade).filter(models.Grade.student_id == student_id).all()
    submissions = db.query(models.Submission).filter(models.Submission.student_id == student_id).all()
    coins = db.query(models.CoinTransaction).filter(models.CoinTransaction.student_id == student_id).all()
    return {
        "student": student,
        "attendances": attendances,
        "grades": grades,
        "submissions": submissions,
        "coins": coins,
    }
