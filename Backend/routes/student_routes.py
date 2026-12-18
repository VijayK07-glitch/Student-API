
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    BackgroundTasks,
    Form,
    HTTPException
)

from typing import Literal
import uuid
from sqlalchemy.orm import Session

from database.connection import get_db, get_session_factory
from controllers import student_controller

from views.student_schema import (
    StudentUpdate,
    StudentResponse
)

from logging_config import logger


router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


# GET - Retrieve all students from selected database
@router.get("/", response_model=list[StudentResponse])
def read_students(
    database_key: Literal[
        "studentmanagement",
        "studentmanagement2"
    ] = "studentmanagement"
):
    SessionFactory = get_session_factory(database_key)
    db = SessionFactory()

    try:
        return student_controller.get_students(db)

    finally:
        db.close()


# PUT - Update student
@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db)
):
    return student_controller.update_student(
        db,
        student_id,
        student
    )


# DELETE - Delete student
@router.delete("/{student_id}")
def remove_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    return student_controller.delete_student(
        db,
        student_id
    )


# GET - Check Excel import status
@router.get("/import/status/{job_id}")
def get_import_status(job_id: str):

    job = student_controller.import_jobs.get(job_id)

    if job is None:
        return {
            "message": "Import job not found"
        }

    return job


# POST - Upload Excel file and start background import
@router.post("/import")
def import_students(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    database_key: Literal[
        "studentmanagement",
        "studentmanagement2"
    ] = Form(...)
):

    filename = file.filename or "unknown"

    file_content = file.file.read()

    job_id = str(uuid.uuid4())

    student_controller.import_jobs[job_id] = {
        "status": "processing",
        "message": "Excel import is in progress",
        "database": database_key
    }

    background_tasks.add_task(
        student_controller.process_excel_background,
        file_content,
        job_id,
        filename,
        database_key
    )

    return {
        "message": "Excel import started",
        "job_id": job_id,
        "database": database_key,
        "status": "processing"
    }
