import pandas as pd
from io import BytesIO
from database.connection import get_session_factory
from models.department_model import Department
from sqlalchemy.orm import Session
from models.department_model import Department
from views.department_schema import DepartmentCreate

import_jobs = {}

def create_department(db: Session, department: DepartmentCreate):
    new_department = Department(
        department_name=department.department_name,
        department_head=department.department_head,
        location=department.location
    )

    db.add(new_department)
    db.commit()
    db.refresh(new_department)

    return new_department

def process_excel_background(
    file_content: bytes,
    job_id: str,
    filename: str,
    database_key: str
):
    import_jobs[job_id] = {
        "status": "processing",
        "message": "Department import is in progress",
        "database": database_key
    }

    SessionFactory = get_session_factory(database_key)
    db = SessionFactory()

    try:
        df = pd.read_excel(BytesIO(file_content))

        required_columns = [
            "department_name",
            "department_head",
            "location"
        ]

        for column in required_columns:
            if column not in df.columns:
                raise ValueError(f"Missing column: {column}")

        departments = []
        seen_departments = set()
        skipped_count = 0

        for _, row in df.iterrows():
            department_name = str(row["department_name"]).strip()

            if not department_name or department_name.lower() == "nan":
                skipped_count += 1
                continue

            if department_name.lower() in seen_departments:
                skipped_count += 1
                continue

            existing = db.query(Department).filter(
                Department.department_name == department_name
            ).first()

            if existing:
                skipped_count += 1
                continue

            seen_departments.add(department_name.lower())

            department = Department(
                department_name=department_name,
                department_head=str(row["department_head"]).strip(),
                location=str(row["location"]).strip()
            )

            departments.append(department)

        db.add_all(departments)
        db.commit()

        import_jobs[job_id] = {
            "status": "completed",
            "message": f"{len(departments)} departments imported successfully. {skipped_count} skipped.",
            "database": database_key,
            "imported_count": len(departments),
            "skipped_count": skipped_count
        }

    except Exception as e:
        db.rollback()

        import_jobs[job_id] = {
            "status": "failed",
            "message": str(e),
            "database": database_key
        }

    finally:
        db.close()