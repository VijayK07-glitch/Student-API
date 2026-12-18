import sqlite3

from database.connection import SessionLocal
from models.student import Student

# Connect to SQLite database
sqlite_db = sqlite3.connect("students.db")

# Create a cursor
sqlite_cursor = sqlite_db.cursor()

# Fetch all student records
sqlite_cursor.execute("SELECT * FROM students")

students_data = sqlite_cursor.fetchall()

# Display the number of records
print("Records fetched from SQLite:", len(students_data))
print("First student record:", students_data[0])

# Create PostgreSQL database session
db = SessionLocal()

try:
    students = []

    for record in students_data:
        student = Student(
            id=record[0],
            name=record[1],
            email=record[2],
            age=record[3]
        )

        students.append(student)

    db.add_all(students)

    db.commit()

    print("Successfully migrated", len(students), "students!")

except Exception as error:
    db.rollback()
    print("Migration failed:", error)

finally:
    db.close()
    sqlite_db.close()