from database.connection import engine

try:
    connection = engine.connect()
    print("PostgreSQL connected successfully!")

    connection.close()

except Exception as error:
    print("Connection failed:", error)