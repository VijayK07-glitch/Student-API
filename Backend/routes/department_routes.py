
from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    BackgroundTasks
)
from typing import Literal
import uuid

from database.connection import get_session_factory
from controllers import department_controller
from models.department_model import Department
from views.department_schema import (
    DepartmentCreate,
    DepartmentResponse
)

router = APIRouter(
    prefix="/departments",
    tags=["Departments"]
)


# POST: Create a single department
@router.post("/", response_model=DepartmentResponse)
def create_department(
    department: DepartmentCreate,
    database_key: Literal[
        "department1",
        "department2"
    ] = "department1"
):
    SessionFactory = get_session_factory(database_key)
    db = SessionFactory()

    try:
        return department_controller.create_department(
            db,
            department
        )
    finally:
        db.close()


# POST: Import departments from Excel
@router.post("/import")
def import_departments(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    database_key: Literal[
        "department1",
        "department2"
    ] = Form(...)
):
    filename = file.filename or "unknown"
    file_content = file.file.read()

    job_id = str(uuid.uuid4())

    background_tasks.add_task(
        department_controller.process_excel_background,
        file_content,
        job_id,
        filename,
        database_key
    )

    return {
        "message": "Department Excel import started",
        "job_id": job_id,
        "database": database_key,
        "status": "processing"
    }


# GET: Check Excel import status
@router.get("/import/status/{job_id}")
def get_department_import_status(job_id: str):

    job = department_controller.import_jobs.get(job_id)

    if job is None:
        return {
            "message": "Import job not found"
        }

    return job


# GET: View all departments from selected database
@router.get("/", response_model=list[DepartmentResponse])
def read_departments(
    database_key: Literal[
        "department1",
        "department2"
    ] = "department1"
):
    SessionFactory = get_session_factory(database_key)
    db = SessionFactory()

    try:
        departments = db.query(Department).all()
        return departments

    finally:
        db.close()
