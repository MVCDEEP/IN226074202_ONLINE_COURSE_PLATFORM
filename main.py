from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

app = FastAPI(
    title="Online Course Platform API",
    description="A complete FastAPI backend for an Online Course Platform",
    version="1.0.0"
)

# ─────────────────────────────────────────────
# In-memory Data Store
# ─────────────────────────────────────────────

courses = [
    {"id": 1, "title": "Python for Beginners", "instructor": "Alice Johnson", "category": "Programming", "price": 499.0, "duration_hours": 10, "rating": 4.8, "enrolled": 0, "available": True},
    {"id": 2, "title": "Web Development with Django", "instructor": "Bob Smith", "category": "Web Development", "price": 799.0, "duration_hours": 20, "rating": 4.5, "enrolled": 0, "available": True},
    {"id": 3, "title": "Data Science with Pandas", "instructor": "Carol White", "category": "Data Science", "price": 999.0, "duration_hours": 25, "rating": 4.7, "enrolled": 0, "available": True},
    {"id": 4, "title": "Machine Learning Basics", "instructor": "David Lee", "category": "AI/ML", "price": 1299.0, "duration_hours": 30, "rating": 4.9, "enrolled": 0, "available": True},
    {"id": 5, "title": "React JS Crash Course", "instructor": "Eva Brown", "category": "Web Development", "price": 699.0, "duration_hours": 15, "rating": 4.6, "enrolled": 0, "available": True},
]

students = [
    {"id": 1, "name": "Ravi Kumar", "email": "ravi@example.com", "enrolled_courses": []},
    {"id": 2, "name": "Priya Sharma", "email": "priya@example.com", "enrolled_courses": []},
]

enrollments = []
progress_tracker = {}   # key: "student_id_course_id"
certificates = []

course_id_counter = 6
student_id_counter = 3
enrollment_id_counter = 1
certificate_id_counter = 1

# ─────────────────────────────────────────────
# Pydantic Models
# ─────────────────────────────────────────────

class CourseCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    instructor: str = Field(..., min_length=2)
    category: str = Field(..., min_length=2)
    price: float = Field(..., gt=0)
    duration_hours: int = Field(..., gt=0)

class CourseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    instructor: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    duration_hours: Optional[int] = Field(None, gt=0)
    available: Optional[bool] = None

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    email: str = Field(..., pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")

class EnrollRequest(BaseModel):
    student_id: int = Field(..., gt=0)
    course_id: int = Field(..., gt=0)

class ProgressUpdate(BaseModel):
    student_id: int = Field(..., gt=0)
    course_id: int = Field(..., gt=0)
    percent_complete: float = Field(..., ge=0, le=100)

# ─────────────────────────────────────────────
# Helper Functions
# ─────────────────────────────────────────────

def find_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    return None

def find_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    return None

def find_enrollment(student_id: int, course_id: int):
    for e in enrollments:
        if e["student_id"] == student_id and e["course_id"] == course_id:
            return e
    return None

def calculate_discounted_price(price: float, discount_percent: float) -> float:
    return round(price * (1 - discount_percent / 100), 2)

def get_progress_key(student_id: int, course_id: int) -> str:
    return f"{student_id}_{course_id}"

# ─────────────────────────────────────────────
# DAY 1 — GET APIs
# ─────────────────────────────────────────────

# Q1 — Home Route
@app.get("/", tags=["General"])
def home():
    return {
        "message": "Welcome to the Online Course Platform API 🎓",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Q2 — List All Courses
@app.get("/courses", tags=["Courses"])
def get_all_courses():
    return {"total": len(courses), "courses": courses}

# Q3 — Get Course by ID
@app.get("/courses/{course_id}", tags=["Courses"])
def get_course_by_id(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail=f"Course with ID {course_id} not found")
    return course

# Q4 — Course Summary / Count
@app.get("/courses/summary/stats", tags=["Courses"])
def course_summary():
    total = len(courses)
    available = sum(1 for c in courses if c["available"])
    categories = list(set(c["category"] for c in courses))
    avg_price = round(sum(c["price"] for c in courses) / total, 2) if total else 0
    return {
        "total_courses": total,
        "available_courses": available,
        "categories": categories,
        "average_price": avg_price
    }

# ─────────────────────────────────────────────
# DAY 2 — POST APIs with Pydantic Validation
# ─────────────────────────────────────────────

# Q5 — Add New Course
@app.post("/courses", status_code=201, tags=["Courses"])
def create_course(course: CourseCreate):
    global course_id_counter
    new_course = {
        "id": course_id_counter,
        "title": course.title,
        "instructor": course.instructor,
        "category": course.category,
        "price": course.price,
        "duration_hours": course.duration_hours,
        "rating": 0.0,
        "enrolled": 0,
        "available": True
    }
    courses.append(new_course)
    course_id_counter += 1
    return {"message": "Course created successfully", "course": new_course}

# Q6 — Register New Student
@app.post("/students", status_code=201, tags=["Students"])
def register_student(student: StudentCreate):
    global student_id_counter
    for s in students:
        if s["email"] == student.email:
            raise HTTPException(status_code=400, detail="Email already registered")
    new_student = {
        "id": student_id_counter,
        "name": student.name,
        "email": student.email,
        "enrolled_courses": []
    }
    students.append(new_student)
    student_id_counter += 1
    return {"message": "Student registered successfully", "student": new_student}

# Q7 — Get All Students
@app.get("/students", tags=["Students"])
def get_all_students():
    return {"total": len(students), "students": students}

# ─────────────────────────────────────────────
# DAY 3 — Helper Functions
# ─────────────────────────────────────────────

# Q8 — Filter Courses by Category / Price Range
@app.get("/courses/filter/search", tags=["Filter"])
def filter_courses(
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, description="Minimum price"),
    max_price: Optional[float] = Query(None, description="Maximum price"),
    available: Optional[bool] = Query(None, description="Filter by availability")
):
    result = courses[:]
    if category is not None:
        result = [c for c in result if c["category"].lower() == category.lower()]
    if min_price is not None:
        result = [c for c in result if c["price"] >= min_price]
    if max_price is not None:
        result = [c for c in result if c["price"] <= max_price]
    if available is not None:
        result = [c for c in result if c["available"] == available]
    return {"total": len(result), "courses": result}

# Q9 — Calculate Discounted Price
@app.get("/courses/{course_id}/discount", tags=["Courses"])
def get_discounted_price(course_id: int, discount: float = Query(..., ge=0, le=100)):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    discounted = calculate_discounted_price(course["price"], discount)
    return {
        "course_id": course_id,
        "title": course["title"],
        "original_price": course["price"],
        "discount_percent": discount,
        "discounted_price": discounted
    }

# ─────────────────────────────────────────────
# DAY 4 — CRUD Operations
# ─────────────────────────────────────────────

# Q10 — Update Course (PUT)
@app.put("/courses/{course_id}", tags=["Courses"])
def update_course(course_id: int, update: CourseUpdate):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if update.title is not None:
        course["title"] = update.title
    if update.instructor is not None:
        course["instructor"] = update.instructor
    if update.category is not None:
        course["category"] = update.category
    if update.price is not None:
        course["price"] = update.price
    if update.duration_hours is not None:
        course["duration_hours"] = update.duration_hours
    if update.available is not None:
        course["available"] = update.available
    return {"message": "Course updated successfully", "course": course}

# Q11 — Delete Course (DELETE)
@app.delete("/courses/{course_id}", tags=["Courses"])
def delete_course(course_id: int):
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    courses.remove(course)
    return {"message": f"Course '{course['title']}' deleted successfully"}

# Q12 — Delete Student (DELETE)
@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(student_id: int):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    students.remove(student)
    return {"message": f"Student '{student['name']}' removed successfully"}

# ─────────────────────────────────────────────
# DAY 5 — Multi-Step Workflow: Enroll → Progress → Certificate
# ─────────────────────────────────────────────

# Q13 — Step 1: Enroll in a Course
@app.post("/enroll", status_code=201, tags=["Workflow"])
def enroll_student(request: EnrollRequest):
    global enrollment_id_counter
    student = find_student(request.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    course = find_course(request.course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    if not course["available"]:
        raise HTTPException(status_code=400, detail="Course is not available for enrollment")
    existing = find_enrollment(request.student_id, request.course_id)
    if existing:
        raise HTTPException(status_code=400, detail="Student already enrolled in this course")
    enrollment = {
        "id": enrollment_id_counter,
        "student_id": request.student_id,
        "course_id": request.course_id,
        "enrolled_at": datetime.now().isoformat(),
        "status": "active"
    }
    enrollments.append(enrollment)
    student["enrolled_courses"].append(request.course_id)
    course["enrolled"] += 1
    progress_key = get_progress_key(request.student_id, request.course_id)
    progress_tracker[progress_key] = {"percent_complete": 0.0, "status": "in_progress"}
    enrollment_id_counter += 1
    return {"message": "Enrollment successful", "enrollment": enrollment}

# Q14 — Step 2: Update Course Progress
@app.put("/progress", tags=["Workflow"])
def update_progress(data: ProgressUpdate):
    student = find_student(data.student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    course = find_course(data.course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    enrollment = find_enrollment(data.student_id, data.course_id)
    if not enrollment:
        raise HTTPException(status_code=400, detail="Student is not enrolled in this course")
    key = get_progress_key(data.student_id, data.course_id)
    status = "completed" if data.percent_complete == 100 else "in_progress"
    progress_tracker[key] = {"percent_complete": data.percent_complete, "status": status}
    return {
        "message": "Progress updated",
        "student": student["name"],
        "course": course["title"],
        "percent_complete": data.percent_complete,
        "status": status
    }

# Q15 — Step 3: Issue Certificate on Completion
@app.post("/certificate", status_code=201, tags=["Workflow"])
def issue_certificate(student_id: int, course_id: int):
    global certificate_id_counter
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    course = find_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    key = get_progress_key(student_id, course_id)
    progress = progress_tracker.get(key)
    if not progress or progress["percent_complete"] < 100:
        raise HTTPException(status_code=400, detail="Course not completed yet. Complete 100% to get certificate.")
    for cert in certificates:
        if cert["student_id"] == student_id and cert["course_id"] == course_id:
            raise HTTPException(status_code=400, detail="Certificate already issued")
    certificate = {
        "id": certificate_id_counter,
        "student_id": student_id,
        "student_name": student["name"],
        "course_id": course_id,
        "course_title": course["title"],
        "issued_at": datetime.now().isoformat(),
        "certificate_no": f"CERT-{certificate_id_counter:04d}"
    }
    certificates.append(certificate)
    certificate_id_counter += 1
    return {"message": "🎉 Certificate issued successfully!", "certificate": certificate}

# Q16 — View All Certificates
@app.get("/certificates", tags=["Workflow"])
def get_all_certificates():
    return {"total": len(certificates), "certificates": certificates}

# ─────────────────────────────────────────────
# DAY 6 — Advanced: Search, Sort, Pagination
# ─────────────────────────────────────────────

# Q17 — Keyword Search
@app.get("/courses/search/keyword", tags=["Advanced"])
def search_courses(keyword: str = Query(..., min_length=1)):
    keyword_lower = keyword.lower()
    result = [
        c for c in courses
        if keyword_lower in c["title"].lower()
        or keyword_lower in c["instructor"].lower()
        or keyword_lower in c["category"].lower()
    ]
    if not result:
        raise HTTPException(status_code=404, detail=f"No courses found for keyword '{keyword}'")
    return {"keyword": keyword, "total": len(result), "courses": result}

# Q18 — Sort Courses
@app.get("/courses/sort/results", tags=["Advanced"])
def sort_courses(
    sort_by: str = Query("price", description="Sort by: price, rating, duration_hours, title"),
    order: str = Query("asc", description="Order: asc or desc")
):
    valid_fields = ["price", "rating", "duration_hours", "title"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"sort_by must be one of {valid_fields}")
    reverse = order == "desc"
    sorted_courses = sorted(courses, key=lambda c: c[sort_by], reverse=reverse)
    return {"sort_by": sort_by, "order": order, "courses": sorted_courses}

# Q19 — Pagination
@app.get("/courses/page/list", tags=["Advanced"])
def paginate_courses(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(3, ge=1, le=10, description="Items per page")
):
    total = len(courses)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = courses[start:end]
    total_pages = (total + page_size - 1) // page_size
    return {
        "page": page,
        "page_size": page_size,
        "total_courses": total,
        "total_pages": total_pages,
        "courses": paginated
    }

# Q20 — Combined Browse (Search + Sort + Paginate)
@app.get("/courses/browse/all", tags=["Advanced"])
def browse_courses(
    keyword: Optional[str] = Query(None, description="Search keyword"),
    category: Optional[str] = Query(None, description="Filter by category"),
    sort_by: str = Query("price", description="Sort by: price, rating, duration_hours, title"),
    order: str = Query("asc", description="Order: asc or desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(3, ge=1, le=10)
):
    result = courses[:]

    # Filter by keyword
    if keyword is not None:
        kw = keyword.lower()
        result = [c for c in result if kw in c["title"].lower() or kw in c["category"].lower() or kw in c["instructor"].lower()]

    # Filter by category
    if category is not None:
        result = [c for c in result if c["category"].lower() == category.lower()]

    # Sort
    valid_fields = ["price", "rating", "duration_hours", "title"]
    if sort_by in valid_fields:
        result = sorted(result, key=lambda c: c[sort_by], reverse=(order == "desc"))

    # Paginate
    total = len(result)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = result[start:end]
    total_pages = (total + page_size - 1) // page_size

    return {
        "filters": {"keyword": keyword, "category": category},
        "sort": {"sort_by": sort_by, "order": order},
        "pagination": {"page": page, "page_size": page_size, "total_courses": total, "total_pages": total_pages},
        "courses": paginated
    }