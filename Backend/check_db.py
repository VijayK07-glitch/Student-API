import sqlite3

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM students")
cursor.execute("DELETE FROM students")
conn.commit()
rows = cursor.fetchall()

print("ID | Name | Email | Age")
print("-" * 50)

for row in rows:
    print(row)

conn.close()