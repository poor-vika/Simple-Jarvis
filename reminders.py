import sqlite3
from datetime import datetime

DB_NAME = "jarvis_reminders.db"


# Create reminder database
def create_table():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            reminder_time TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


# Add a reminder
def add_reminder(task, reminder_time):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO reminders (task, reminder_time) VALUES (?, ?)",
        (task, reminder_time)
    )

    conn.commit()
    conn.close()

    return "Reminder saved successfully!"


# Show all reminders
def get_reminders():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, task, reminder_time
        FROM reminders
        WHERE completed = 0
        ORDER BY reminder_time
    """)

    reminders = cursor.fetchall()

    conn.close()

    return reminders


# Delete a reminder
def delete_reminder(reminder_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM reminders WHERE id = ?",
        (reminder_id,)
    )

    conn.commit()
    conn.close()

    return "Reminder deleted successfully!"

def get_due_reminders():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        SELECT id, task
        FROM reminders
        WHERE completed = 0 AND reminder_time <= ?
    """, (current_time,))

    due_reminders = cursor.fetchall()

    conn.close()
    return due_reminders


def mark_reminder_completed(reminder_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE reminders SET completed = 1 WHERE id = ?",
        (reminder_id,)
    )

    conn.commit()
    conn.close()