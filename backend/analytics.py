from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import AssessmentResult, Enrollment, Course, User

router = APIRouter()

@router.get("/district")
def district_analytics(db: Session = Depends(get_db)):
    courses = db.query(Course).all()
    
    data = {}
    for course in courses:
        district = course.district
        if district not in data:
            data[district] = {
                "district": district,
                "total_enrollments": 0,
                "total_passed": 0,
                "average_score": 0,
                "scores": []
            }
        
        enrollments = db.query(Enrollment).filter(Enrollment.course_id == course.id).count()
        data[district]["total_enrollments"] += enrollments
        
        results = db.query(AssessmentResult).filter(AssessmentResult.course_id == course.id).all()
        for result in results:
            if result.passed == "yes":
                data[district]["total_passed"] += 1
            data[district]["scores"].append(result.score)
    
    for district in data:
        scores = data[district]["scores"]
        if scores:
            data[district]["average_score"] = int(sum(scores) / len(scores))
        del data[district]["scores"]
    
    return list(data.values())

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    total_students = db.query(User).filter(User.role == "student").count()
    total_courses = db.query(Course).count()
    total_enrollments = db.query(Enrollment).count()
    total_certificates = db.query(AssessmentResult).filter(AssessmentResult.passed == "yes").count()
    
    return {
        "total_students": total_students,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_certificates_issued": total_certificates
    }