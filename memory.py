import sqlite3

# Connect to database

connection = sqlite3.connect("jarvis.db")

cursor = connection.cursor()


# Create memory table

cursor.execute("""
CREATE TABLE IF NOT EXISTS conversations (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    role TEXT,

    message TEXT

)
""")

connection.commit()

connection.close()


# Save conversation

def save_message(role, message):

    connection = sqlite3.connect("jarvis.db")

    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO conversations (role, message) VALUES (?, ?)",
        (role, message)
    )

    connection.commit()

    connection.close()


# Retrieve previous conversations

def get_history():

    connection = sqlite3.connect("jarvis.db")

    cursor = connection.cursor()

    cursor.execute("""
        SELECT role, message
        FROM conversations
        ORDER BY id DESC
        LIMIT 20
    """)

    data = cursor.fetchall()

    connection.close()

    return data[::-1]