from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class Course(BaseModel):
    id: int
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: float = Field(..., ge=0)

@app.post("/courses")
def add_course(course: Course):
    for c in courses:
        if c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")
    courses.append(course.model_dump())
    return course

@app.get("/courses")
def get_courses(
    keyword: str | None = None,
    min_fee: float | None = Query(None, ge=0),
    max_fee: float | None = Query(None, ge=0)
):
    result = courses

    if keyword:
        keyword = keyword.lower()
        result = [c for c in result if keyword in c["name"].lower() or keyword in c["code"].lower()]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return result

@app.get("/courses/{course_id}")
def get_course(course_id: int):
    for c in courses:
        if c["id"] == course_id:
            return c
    raise HTTPException(status_code=404, detail="Course not found")

@app.put("/courses/{course_id}")
def update_course(course_id: int, course: Course):
    for c in courses:
        if c["id"] != course_id and c["code"] == course.code:
            raise HTTPException(status_code=400, detail="Course code already exists")

    for i in range(len(courses)):
        if courses[i]["id"] == course_id:
            courses[i] = course.model_dump()
            return course

    raise HTTPException(status_code=404, detail="Course not found")

@app.delete("/courses/{course_id}")
def delete_course(course_id: int):
    for i in range(len(courses)):
        if courses[i]["id"] == course_id:
            return courses.pop(i)
    raise HTTPException(status_code=404, detail="Course not found")
