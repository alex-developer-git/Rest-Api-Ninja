from typing import Optional
from ninja import Schema


class StudentCreateSchema(Schema):
    first_name: str
    last_name: str
    email: str


class StudentUpdateSchema(Schema):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None


class StudentOutSchema(Schema):
    id: int
    first_name: str
    last_name: str
    email: str


class CourseCreateSchema(Schema):
    title: str
    description: Optional[str] = ""


class CourseUpdateSchema(Schema):
    title: Optional[str] = None
    description: Optional[str] = None


class CourseOutSchema(Schema):
    id: int
    title: str
    description: str


class EnrollmentCreateSchema(Schema):
    student_id: int
    course_id: int


class EnrollmentOutSchema(Schema):
    id: int
    student_id: int
    course_id: int
    enrolled_at: str


class ExamResultCreateSchema(Schema):
    grade: float


class ExamResultOutSchema(Schema):
    id: int
    enrollment_id: int
    grade: float
    created_at: str


class CourseAverageOutSchema(Schema):
    course_id: int
    course_title: str
    average_grade: float