
import pandas as pd

from models.student import Student
from database.connection import SessionLocal

# Step 1: Read Excel file
df = pd.read_excel("students.xlsx")

# Step 2: Clean column names
df.columns = df.columns.str.strip().str.lower()
df = df.rename(columns={"id no": "id"})

# Step 3: Create database session
db = SessionLocal()

try:
    # Step 4: Prepare student records
    students = []

    for _, row in df.iterrows():
        student = Student(
            name=row["name"],
            email=row["email"],
            age=int(row["age"])
        )

        students.append(student)

    # Step 5: Add records to database
    db.add_all(students)

    # Step 6: Save changes
    db.commit()

    print(f"Successfully inserted {len(students)} students!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()
