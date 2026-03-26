from fastapi import FastAPI
from database import engine, Base
import models
from auth import router as auth_router
from courses import router as courses_router
from enrollments import router as enrollments_router
from assessments import router as assessments_router
from certificates import router as certificates_router
from analytics import router as analytics_router

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth_router, prefix="/auth", tags=["Auth"])
app.include_router(courses_router, prefix="/courses", tags=["Courses"])
app.include_router(enrollments_router, prefix="/enrollments", tags=["Enrollments"])
app.include_router(assessments_router, prefix="/assessments", tags=["Assessments"])
app.include_router(certificates_router, prefix="/certificates", tags=["Certificates"])
app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])

@app.get("/")
def home():
    return {"message": "SkillTN backend is running!"}