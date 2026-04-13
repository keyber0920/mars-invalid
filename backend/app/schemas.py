from pydantic import BaseModel, EmailStr
from typing import List, Optional
from enum import Enum

class RoleEnum(str, Enum):
    admin = "admin"
    teacher = "teacher"
    student = "student"

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: RoleEnum

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
    coin_balance: int
    is_active: bool
    class Config:
        from_attributes = True

class GroupBase(BaseModel):
    name: str
    description: Optional[str] = None

class GroupCreate(GroupBase):
    teacher_id: Optional[int]

class GroupRead(GroupBase):
    id: int
    teacher_id: Optional[int]
    class Config:
        from_attributes = True

class AttendanceBase(BaseModel):
    student_id: int
    group_id: int
    present: bool

class AttendanceRead(AttendanceBase):
    id: int
    class Config:
        from_attributes = True

class GradeBase(BaseModel):
    student_id: int
    group_id: int
    score: int
    note: Optional[str] = None

class GradeRead(GradeBase):
    id: int
    class Config:
        from_attributes = True

class HomeworkBase(BaseModel):
    group_id: int
    title: str
    description: str
    due_date: Optional[str] = None

class HomeworkRead(HomeworkBase):
    id: int
    class Config:
        from_attributes = True

class SubmissionBase(BaseModel):
    homework_id: int
    student_id: int
    text: str

class SubmissionRead(SubmissionBase):
    id: int
    status: str
    class Config:
        from_attributes = True

class CoinAction(BaseModel):
    student_id: int
    group_id: int
    amount: int
    reason: str

class HomeworkSubmission(BaseModel):
    homework_id: int
    text: str
