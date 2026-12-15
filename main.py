
from fastapi import FastAPI

from database.connection import Base, engine
from models.student import Student
from routes.student_routes import router as student_router


# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(
    title="Student Management API",
    description="CRUD operations using FastAPI and MVC pattern",
    version="1.0.0"
)


# Register student routes
app.include_router(student_router)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Student Management API is running"
    }
