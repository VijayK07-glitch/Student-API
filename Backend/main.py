from routes import department_routes
from fastapi import FastAPI

from database.connection import Base, engine
from models.student import Student
from routes.student_routes import router as student_router
from database.connection import Base, create_database_engine
from models.department_model import Department

# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(
    title="Student Management API",
    description="CRUD operations using FastAPI and MVC pattern",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register student routes
app.include_router(student_router)

app.include_router(department_routes.router)

# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Student Management API is running"
    }

for database_key in ["department1", "department2"]:
    engine = create_database_engine(database_key)
    Base.metadata.create_all(bind=engine)