from database.connection import test_connection

try:
    database_name = test_connection()
    print("SQL Server connected successfully!")
    print("Database:", database_name)

except Exception as e:
    print("Connection failed:")
    print(e)