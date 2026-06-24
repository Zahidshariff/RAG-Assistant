import mysql.connector

try:
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="rag_chat"
    )

    print("Connected Successfully!")

except Exception as e:
    print("Error:", e)