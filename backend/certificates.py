from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import AssessmentResult, User, Course
import qrcode
import hashlib
import base64
from io import BytesIO

router = APIRouter()

@router.get("/{user_id}/{course_id}")
def get_certificate(user_id: int, course_id: int, db: Session = Depends(get_db)):
    result = db.query(AssessmentResult).filter(
        AssessmentResult.user_id == user_id,
        AssessmentResult.course_id == course_id,
        AssessmentResult.passed == "yes"
    ).first()

    if not result:
        raise HTTPException(status_code=404, detail="No passing result found!")

    user = db.query(User).filter(User.id == user_id).first()
    course = db.query(Course).filter(Course.id == course_id).first()

    cert_data = f"SkillTN|{user.name}|{course.title}|{result.score}"
    cert_hash = hashlib.sha256(cert_data.encode()).hexdigest()

    qr = qrcode.make(cert_hash)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()

    return {
        "student_name": user.name,
        "course_title": course.title,
        "score": result.score,
        "certificate_hash": cert_hash,
        "qr_code": qr_base64
    }

@router.get("/verify/{cert_hash}")
def verify_certificate(cert_hash: str, db: Session = Depends(get_db)):
    results = db.query(AssessmentResult).filter(AssessmentResult.passed == "yes").all()
    for result in results:
        user = db.query(User).filter(User.id == result.user_id).first()
        course = db.query(Course).filter(Course.id == result.course_id).first()
        cert_data = f"SkillTN|{user.name}|{course.title}|{result.score}"
        computed_hash = hashlib.sha256(cert_data.encode()).hexdigest()
        if computed_hash == cert_hash:
            return {"valid": True, "student_name": user.name, "course_title": course.title, "score": result.score}

    return {"valid": False, "message": "Certificate not found!"}