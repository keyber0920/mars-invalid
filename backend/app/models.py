from sqlalchemy import Column, ForeignKey, Integer, String, DateTime, Boolean, Text, Enum, func
from sqlalchemy.orm import relationship
from .database import Base
import enum

class RoleEnum(str, enum.Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), nullable=False)
    coin_balance = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    teacher_groups = relationship("Group", back_populates="teacher")
    memberships = relationship("StudentGroup", back_populates="student")
    attendance = relationship("Attendance", back_populates="student")
    grades = relationship("Grade", back_populates="student")
    submissions = relationship("Submission", back_populates="student")
    coins = relationship("CoinTransaction", back_populates="student")

class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    teacher = relationship("User", back_populates="teacher_groups")
    students = relationship("StudentGroup", back_populates="group")
    homeworks = relationship("Homework", back_populates="group")

class StudentGroup(Base):
    __tablename__ = "student_groups"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)

    student = relationship("User", back_populates="memberships")
    group = relationship("Group", back_populates="students")

class Attendance(Base):
    __tablename__ = "attendance"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    date = Column(DateTime, server_default=func.now())
    present = Column(Boolean, default=True)

    student = relationship("User", back_populates="attendance")
    group = relationship("Group")

class Grade(Base):
    __tablename__ = "grades"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    score = Column(Integer, nullable=False)
    note = Column(Text, nullable=True)
    date = Column(DateTime, server_default=func.now())

    student = relationship("User", back_populates="grades")
    group = relationship("Group")

class Homework(Base):
    __tablename__ = "homeworks"
    id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    due_date = Column(String, nullable=True)

    group = relationship("Group", back_populates="homeworks")
    submissions = relationship("Submission", back_populates="homework")

class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True, index=True)
    homework_id = Column(Integer, ForeignKey("homeworks.id"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    text = Column(Text, nullable=False)
    submitted_at = Column(DateTime, server_default=func.now())
    status = Column(String, default="submitted")

    homework = relationship("Homework", back_populates="submissions")
    student = relationship("User", back_populates="submissions")

class CoinTransaction(Base):
    __tablename__ = "coin_transactions"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=True)
    amount = Column(Integer, nullable=False)
    reason = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    student = relationship("User", back_populates="coins")
    group = relationship("Group")
