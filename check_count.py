
from database.connection import SessionLocal
from models.student import Student

db = SessionLocal()

try:
    total_students = db.query(Student).count()

    print("Total students in database:", total_students)

finally:
    db.close()
