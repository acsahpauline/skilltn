from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Course
from pydantic import BaseModel

router = APIRouter()

class CourseCreate(BaseModel):
    title: str
    description: str
    district: str
    language: str = "Tamil"

@router.post("/")
def create_course(data: CourseCreate, db: Session = Depends(get_db)):
    new_course = Course(
        title=data.title,
        description=data.description,
        district=data.district,
        language=data.language
    )
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return {"message": "Course created successfully!", "course_id": new_course.id}

@router.get("/")
def get_all_courses(db: Session = Depends(get_db)):
    courses = db.query(Course).all()
    return courses