import sqlite3

db = sqlite3.connect("students.db")

cursor = db.cursor()

cursor.execute("SELECT COUNT(*) FROM students")

total_students = cursor.fetchone()[0]

print("Total students in SQLite:", total_students)

db.close()