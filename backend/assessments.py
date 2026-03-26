from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Question, AssessmentResult, Enrollment
from pydantic import BaseModel
from typing import List

router = APIRouter()

class QuestionCreate(BaseModel):
    course_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str

class Answer(BaseModel):
    question_id: int
    selected_answer: str

class SubmitAssessment(BaseModel):
    user_id: int
    course_id: int
    answers: List[Answer]

@router.post("/questions/")
def add_question(data: QuestionCreate, db: Session = Depends(get_db)):
    question = Question(
        course_id=data.course_id,
        question_text=data.question_text,
        option_a=data.option_a,
        option_b=data.option_b,
        option_c=data.option_c,
        option_d=data.option_d,
        correct_answer=data.correct_answer
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return {"message": "Question added!", "question_id": question.id}

@router.get("/questions/{course_id}")
def get_questions(course_id: int, db: Session = Depends(get_db)):
    questions = db.query(Question).filter(Question.course_id == course_id).all()
    return questions

@router.post("/submit/")
def submit_assessment(data: SubmitAssessment, db: Session = Depends(get_db)):
    questions = db.query(Question).filter(Question.course_id == data.course_id).all()
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this course")

    correct = 0
    for answer in data.answers:
        question = db.query(Question).filter(Question.id == answer.question_id).first()
        if question and question.correct_answer == answer.selected_answer:
            correct += 1

    score = int((correct / len(questions)) * 100)
    passed = "yes" if score >= 50 else "no"

    result = AssessmentResult(
        user_id=data.user_id,
        course_id=data.course_id,
        score=score,
        passed=passed
    )
    db.add(result)
    db.commit()
    db.refresh(result)

    return {
        "message": "Assessment submitted!",
        "score": score,
        "passed": passed
    }