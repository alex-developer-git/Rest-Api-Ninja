from django.db.models import Avg
from django.shortcuts import get_object_or_404
from ninja import Router
from ninja_jwt.authentication import JWTAuth
from .models import Student, Course, Enrollment, ExamResult
from .schemas import (StudentCreateSchema, StudentUpdateSchema, StudentOutSchema, CourseCreateSchema,
                      CourseUpdateSchema,
                      CourseOutSchema, EnrollmentCreateSchema, EnrollmentOutSchema, ExamResultCreateSchema,
                      ExamResultOutSchema, CourseAverageOutSchema, )

router = Router(auth=JWTAuth())


def serialize_student(student: Student) -> dict:
    """
    Convert a Student instance into a serializable dictionary.
    """
    return {"id": student.id, "first_name": student.first_name, "last_name": student.last_name,
            "email": student.email, }


def serialize_course(course: Course) -> dict:
    """
    Convert a Course instance into a serializable dictionary.
    """
    return {"id": course.id, "title": course.title, "description": course.description, }


def serialize_enrollment(enrollment: Enrollment) -> dict:
    """
    Convert an Enrollment instance into a serializable dictionary.
    """
    return {"id": enrollment.id, "student_id": enrollment.student_id, "course_id": enrollment.course_id,
            "enrolled_at": enrollment.enrolled_at.isoformat(), }


def serialize_exam_result(result: ExamResult) -> dict:
    """
    Convert an ExamResult instance into a serializable dictionary.
    """
    return {"id": result.id, "enrollment_id": result.enrollment_id, "grade": result.grade,
            "created_at": result.created_at.isoformat(), }


@router.post("/create-student", response=StudentOutSchema)
def create_student(request, payload: StudentCreateSchema) -> dict:
    """
    Create a new student.
    """
    student = Student.objects.create(**payload.dict())
    return serialize_student(student)


@router.get("/list-students", response=list[StudentOutSchema])
def list_students(request) -> list[dict]:
    """
    Retrieve all students.
    """
    students = Student.objects.all()
    return [serialize_student(student) for student in students]


@router.get("/get-student/{student_id}", response=StudentOutSchema)
def get_student(request, student_id: int) -> dict:
    """
    Retrieve a single student by ID.
    """
    student = get_object_or_404(Student, id=student_id)
    return serialize_student(student)


@router.put("/update-student/{student_id}", response=StudentOutSchema)
def update_student(request, student_id: int, payload: StudentUpdateSchema) -> dict:
    """
    Update a student.
    """
    student = get_object_or_404(Student, id=student_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(student, attr, value)
    student.save()
    return serialize_student(student)


@router.delete("/delete-student/{student_id}", response=dict)
def delete_student(request, student_id: int) -> dict:
    """
    Delete a student.
    """
    student = get_object_or_404(Student, id=student_id)
    student.delete()
    return {"success": True}


@router.post("/create-course", response=CourseOutSchema)
def create_course(request, payload: CourseCreateSchema) -> dict:
    """
    Create a new course.
    """
    course = Course.objects.create(**payload.dict())
    return serialize_course(course)


@router.get("/list-courses", response=list[CourseOutSchema])
def list_courses(request) -> list[dict]:
    """
    Retrieve all courses.
    """
    courses = Course.objects.all()
    return [serialize_course(course) for course in courses]


@router.get("/get-course/{course_id}", response=CourseOutSchema)
def get_course(request, course_id: int) -> dict:
    """
    Retrieve a single course by ID.
    """
    course = get_object_or_404(Course, id=course_id)
    return serialize_course(course)


@router.put("/update-course/{course_id}", response=CourseOutSchema)
def update_course(request, course_id: int, payload: CourseUpdateSchema) -> dict:
    """
    Update a course.
    """
    course = get_object_or_404(Course, id=course_id)
    for attr, value in payload.dict(exclude_unset=True).items():
        setattr(course, attr, value)
    course.save()
    return serialize_course(course)


@router.delete("/delete-course/{course_id}", response=dict)
def delete_course(request, course_id: int) -> dict:
    """
    Delete a course.
    """
    course = get_object_or_404(Course, id=course_id)
    course.delete()
    return {"success": True}


@router.post("/create-enrollment", response=EnrollmentOutSchema)
def create_enrollment(request, payload: EnrollmentCreateSchema) -> dict:
    """
    Register a student for a course.
    """
    student = get_object_or_404(Student, id=payload.student_id)
    course = get_object_or_404(Course, id=payload.course_id)
    enrollment = Enrollment.objects.create(student=student, course=course, )
    return serialize_enrollment(enrollment)


@router.get("/list-enrollments", response=list[EnrollmentOutSchema])
def list_enrollments(request) -> list[dict]:
    """
    Retrieve all enrollments.
    """
    enrollments = Enrollment.objects.all()
    return [serialize_enrollment(enrollment) for enrollment in enrollments]


@router.post("/enrollments/{enrollment_id}/exam-result", response=ExamResultOutSchema)
def create_exam_result(request, enrollment_id: int, payload: ExamResultCreateSchema) -> dict:
    """
    Assign an exam grade to a student's enrollment.
    """
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)

    result = ExamResult.objects.create(enrollment=enrollment, grade=payload.grade, )
    return serialize_exam_result(result)


@router.get("/courses/{course_id}/average-grade", response=CourseAverageOutSchema)
def get_course_average(request, course_id: int) -> dict:
    """
    Calculate the average grade for a course.
    """
    course = get_object_or_404(Course, id=course_id)
    avg_grade = ExamResult.objects.filter(enrollment__course=course).aggregate(avg=Avg("grade"))["avg"] or 0
    return {"course_id": course.id, "course_title": course.title, "average_grade": round(avg_grade, 2), }
