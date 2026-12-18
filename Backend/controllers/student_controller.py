
import pandas as pd
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
import io

from database.connection import get_session_factory
from models.student import Student
from views.student_schema import StudentCreate, StudentUpdate
from logging_config import logger


# Store import job statuses
import_jobs = {}


# GET - Retrieve all students
def get_students(db: Session):

    students = db.query(Student).all()

    return students


# GET - Retrieve student by ID
def get_student(db: Session, student_id: int):

    student = db.query(Student).filter(
        Student.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# POST - Create a new student
def create_student(db: Session, student: StudentCreate):

    existing_student = db.query(Student).filter(
        Student.email == student.email
    ).first()

    if existing_student:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    new_student = Student(
        name=student.name,
        email=student.email,
        age=student.age
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return new_student


# PUT - Update student
def update_student(
    db: Session,
    student_id: int,
    student_data: StudentUpdate
):

    student = get_student(db, student_id)

    student.name = student_data.name
    student.email = student_data.email
    student.age = student_data.age

    db.commit()
    db.refresh(student)

    return student


# DELETE - Delete student
def delete_student(db: Session, student_id: int):

    student = get_student(db, student_id)

    db.delete(student)
    db.commit()

    return {
        "message": "Student deleted successfully"
    }


# EXCEL IMPORT - Insert multiple students
def import_students(db: Session, file: UploadFile):

    try:

        df = pd.read_excel(file.file)

        df.columns = df.columns.str.strip().str.lower()

        required_columns = ["name", "email", "age"]

        for column in required_columns:
            if column not in df.columns:
                raise HTTPException(
                    status_code=400,
                    detail=f"Missing required column: {column}"
                )

        if df.empty:
            raise HTTPException(
                status_code=400,
                detail="Excel file is empty"
            )

        students = []
        seen_emails = set()

        for _, row in df.iterrows():

            email = str(row["email"]).strip().lower()

            if not email or email == "nan":
                raise HTTP
            Exception(
                    status_code=400,
                    detail="Email cannot be empty"
                )

            if email in seen_emails:
                raise HTTPException(
                    status_code=400,
                    detail=f"Duplicate email in Excel: {email}"
                )

            existing = db.query(Student).filter(
                Student.email == email
            ).first()

            if existing:
                raise HTTPException(
                    status_code=400,
                    detail=f"Email already exists: {email}"
                )

            seen_emails.add(email)

            student = Student(
                name=str(row["name"]).strip(),
                email=email,
                age=int(row["age"])
            )

            students.append(student)

        db.add_all(students)
        db.commit()

        return {
            "message": "Data inserted successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="Excel import failed. Check the file and data."
        )


# BACKGROUND TASK - Process Excel import
def process_excel_background(
    file_content: bytes,
    job_id: str,
    filename: str,
    database_key: str
):

    logger.info(
        "Excel import started | Filename: %s | Job ID: %s | Database: %s",
        filename,
        job_id,
        database_key
    )

    db = None

    try:

        # Connect to the selected database
        SessionFactory = get_session_factory(database_key)
        db = SessionFactory()

        # Read Excel file
        df = pd.read_excel(io.BytesIO(file_content))

        # Clean column names
        df.columns = df.columns.str.strip().str.lower()

        # Check required columns
        required_columns = ["name", "email", "age"]

        for column in required_columns:
            if column not in df.columns:
                raise ValueError(
                    f"Missing required column: {column}"
                )

        # Check empty Excel file
        if df.empty:
            raise ValueError("Excel file is empty")

        students = []
        seen_emails = set()
        skipped_count = 0

        # Validate each student record
        for _, row in df.iterrows():

            email = str(row["email"]).strip().lower()

            if not email or email == "nan":
                raise ValueError("Email cannot be empty")

            if email in seen_emails:
                logger.info("Skipping duplicate email in Excel: %s", email)
                continue    

            existing = db.query(Student).filter(
                Student.email == email
            ).first()

            if existing:
                logger.info("Skipping duplicate email: %s", email)
                continue

            seen_emails.add(email)

            student = Student(
                name=str(row["name"]).strip(),
                email=email,
                age=int(row["age"])
            )

            students.append(student)

        # Insert into selected PostgreSQL database
        db.add_all(students)
        db.commit()

        logger.info(
            "Excel import completed successfully | Filename: %s | Job ID: %s | Database: %s | Total records: %s",
            filename,
            job_id,
            database_key,
            len(students)
        )

        import_jobs[job_id] = {
            "status": "completed",
            "message": (
                f"{len(students)} students imported successfully. "
                f"{skipped_count} students skipped due to duplicate emails."
            ),
            "database": database_key,
            "imported_count": len(students),
            "skipped_count": skipped_count
}

    except Exception as error:

        if db is not None:
            db.rollback()

        logger.exception(
            "Excel import failed | Filename: %s | Job ID: %s | Error: %s",
            filename,
            job_id,
            str(error)
        )

        import_jobs[job_id] = {
            "status": "failed",
            "message": str(error),
            "database": database_key
        }

    finally:

        if db is not None:
            db.close()
