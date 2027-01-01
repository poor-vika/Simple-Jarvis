from datetime import datetime
import os
import json
from reminders import (
    create_table,
    add_reminder,
    get_reminders,
    delete_reminder,
    get_due_reminders,
    mark_reminder_completed
)
from flask import Flask, render_template, request, jsonify
from google import genai
from desktop_automation import desktop_control
from memory import save_message, get_history


app = Flask(__name__)
create_table()

# Connect Gemini

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)


# Understand desktop commands using Gemini

def understand_command(message):

    command_prompt = """
    You are JARVIS, a desktop assistant.

    Understand the user's request and identify desktop actions.

    Supported commands:
    - open youtube
    - youtube search <query>
    - open google
    - google search <query>
    - open spotify
    - open notepad
    - open calculator
    - open vscode
    - open downloads
    - open desktop
    - take screenshot
    - open terminal
    - open cmd
    - open powershell

    Rules:
    1. Only identify desktop-related requests.
    2. Convert natural language into supported commands.
    3. For normal conversation, return false.
    4. Never generate unsupported commands.
    5. Return valid JSON only.

    Format:

    {
        "is_desktop_command": true,
        "commands": ["open youtube"]
    }

    For normal conversation:

    {
        "is_desktop_command": false,
        "commands": []
    }
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=command_prompt + "\nUser message: " + message,
        config={
            "response_mime_type": "application/json"
        }
    )

    return json.loads(response.text)


# Homepage

@app.route("/")
def home():

    return render_template("index.html")


# AI response

@app.route("/ask", methods=["POST"])
def ask():

    data = request.get_json()
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Please enter a message"}), 400

    try:

        msg = message.lower().strip()

        # Check whether the user wants to create a reminder
        if "remind me" in message.lower():
            reminder_data = understand_reminder(message)
            if reminder_data.get("is_reminder"):
                task = reminder_data["task"]
                reminder_time = reminder_data["reminder_time"]

                add_reminder(task, reminder_time)
                return jsonify({"response": f"Sure! I've saved your reminder to {task} for {reminder_time}."
                                })

    except Exception as e:
        print("Reminder error:", e)

        return jsonify({
            "response": "Sorry, I couldn't save that reminder. Please try again."
        })

        # Direct system information commands
        system_commands = [
            "tell me the time",
            "what time is it",
            "current time",
            "time now",
            "tell me the date",
            "what is the date",
            "today's date",
            "check battery",
            "battery status",
            "check system",
            "operating system",
            "check cpu",
            "cpu usage",
            "check ram",
            "ram usage",
            "memory usage"
        ]

        # Direct terminal commands
        terminal_commands = {
            "open terminal": "open terminal",
            "open cmd": "open terminal",
            "open command prompt": "open terminal",
            "open powershell": "open powershell"
        }

        # Handle terminal commands directly
        if msg in terminal_commands:

            answer = desktop_control(terminal_commands[msg])

            save_message("user", message)
            save_message("model", answer)

            return jsonify({"response": answer})

        # Handle system information directly
        if any(cmd in msg for cmd in system_commands):

            answer = desktop_control(msg)

            save_message("user", message)
            save_message("model", answer)

            return jsonify({"response": answer})

        # Understand other desktop commands
        intent = understand_command(message)

        if intent.get("is_desktop_command"):

            commands = intent.get("commands", [])

            allowed_actions = [
                "open youtube",
                "youtube search ",
                "open google",
                "google search ",
                "open spotify",
                "open notepad",
                "open calculator",
                "open vscode",
                "open downloads",
                "open desktop",
                "take screenshot"
            ]

            results = []

            for command in commands:

                command = command.lower().strip()

                if any(command.startswith(action) for action in allowed_actions):

                    result = desktop_control(command)
                    results.append(result)

            answer = " ".join(results)

            if not answer:
                answer = "I couldn't perform that action."

            save_message("user", message)
            save_message("model", answer)

            return jsonify({"response": answer})

        # Normal Gemini conversation
        history = get_history()

        contents = []

        for role, old_message in history:

            contents.append({
                "role": role,
                "parts": [{"text": old_message}]
            })

        contents.append({
            "role": "user",
            "parts": [{"text": message}]
        })

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents
        )

        answer = response.text

        save_message("user", message)
        save_message("model", answer)

        return jsonify({"response": answer})

    except Exception as e:

        print("Error:", e)

        return jsonify({
            "error": str(e)
        }), 500

# Create a reminder
def understand_reminder(message):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    prompt = f"""
    You are JARVIS, a reminder assistant.

    Current local date and time: {current_time}

    Analyze this message:
    {message}

    If the user wants to create a reminder, return ONLY JSON:
    {{
        "is_reminder": true,
        "task": "reminder task",
        "reminder_time": "YYYY-MM-DD HH:MM:SS"
    }}

    If the user is not creating a reminder, return:
    {{
        "is_reminder": false
    }}

    Convert relative times like 'in 30 minutes' and
    'tomorrow at 10 AM' using the current date and time.
    Do not invent a time if the user hasn't provided one.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return json.loads(response.text)

@app.route("/add_reminder", methods=["POST"])
def add_new_reminder():

    data = request.get_json()

    task = data.get("task")
    reminder_time = data.get("reminder_time")

    if not task or not reminder_time:
        return jsonify({"error": "Task and time are required"}), 400

    result = add_reminder(task, reminder_time)

    return jsonify({"response": result})


# Get reminders

@app.route("/get_reminders")
def show_reminders():

    reminders = get_reminders()

    return jsonify([
        {
            "id": r[0],
            "task": r[1],
            "reminder_time": r[2]
        }
        for r in reminders
    ])


# Delete a reminder

@app.route("/delete_reminder/<int:reminder_id>", methods=["DELETE"])
def remove_reminder(reminder_id):

    delete_reminder(reminder_id)

    return jsonify({
        "response": "Reminder deleted successfully!"
    })

@app.route("/check_reminders")
def check_reminders():
    due_reminders = get_due_reminders()

    for reminder in due_reminders:
        mark_reminder_completed(reminder[0])

    return jsonify([
        {
            "id": reminder[0],
            "task": reminder[1]
        }
        for reminder in due_reminders
    ])

# Retrieve chat history

@app.route("/history")
def history():

    messages = get_history()

    return jsonify([

        {
            "role": role,
            "message": message
        }

        for role, message in messages

    ])


# Desktop automation API

@app.route("/automate", methods=["POST"])
def automate():

    data = request.get_json()

    command = data.get("command", "")

    response = desktop_control(command)

    return jsonify({
        "response": response
    })


# Run Flask

if __name__ == "__main__":

    app.run(debug=True)