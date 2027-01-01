import pyautogui
import webbrowser
import subprocess
import os
import urllib.parse
import psutil
import platform
from datetime import datetime


pyautogui.FAILSAFE = True


def desktop_control(command):

    command = command.lower().strip()


    if " and " in command:

        tasks = command.split(" and ")

        results = []

        for task in tasks:
            result = desktop_control(task)
            results.append(result)

        return " ".join(results)
        # Open CMD
        # Open CMD
    if command in ["open terminal", "open cmd", "open command prompt"]:
        subprocess.Popen(
            "cmd.exe",
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        return "Opening Command Prompt."

    
    elif command == "open powershell":
        subprocess.Popen(
            "powershell.exe",
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        return "Opening PowerShell."
    
    if "chrome" in command:
        webbrowser.open("https://www.google.com")
        return "Opening Chrome."

    # Open websites
    if "youtube" in command:
        if "search" in command:
            query = command.split("search", 1)[1].strip()
            url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
            webbrowser.open(url)
            return "Searching YouTube for " + query

        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    elif "google" in command:
        webbrowser.open("https://www.google.com")
        return "Opening Google."

    # Open applications
    elif "spotify" in command:
        webbrowser.open("https://open.spotify.com/user/lmxpsi1zjjag8k4yc6kfh3sgj?si=1277d4ddb93c435b")
        return "Opening Spotify."

    elif "notepad" in command:
        subprocess.Popen(["notepad.exe"])
        return "Opening Notepad."

    elif "calculator" in command:
        subprocess.Popen(["calc.exe"])
        return "Opening Calculator."

    elif "vscode" in command or "vs code" in command:
        subprocess.Popen(["code"])
        return "Opening VS Code."

    # Open folders
    elif "downloads" in command:
        os.startfile(os.path.expanduser("~/Downloads"))
        return "Opening Downloads folder."

    elif "desktop" in command:
        os.startfile(os.path.expanduser("~/Desktop"))
        return "Opening Desktop folder."

    # Google search
    elif "google" in command:
        if "search" in command:
            query = command.split("search", 1)[1].strip()
            if query.startswith("for "):
                query = query[4:]
            url = "https://www.google.com/search?q=" + urllib.parse.quote(query)
            webbrowser.open(url)

            return "Searching Google for " + query

        webbrowser.open("https://www.google.com")
        return "Opening Google."

    # Screenshot
    elif "screenshot" in command:
        screenshot = pyautogui.screenshot()
        screenshot.save("jarvis_screenshot.png")
        return "Screenshot saved."

        # Current Date and Time

    elif "time" in command:
        now = datetime.now()
        return now.strftime("The current time is %I:%M %p.")
    elif "date" in command:
        now = datetime.now()
        return now.strftime("Today's date is %d %B %Y.")


    # Battery Percentage

    elif "battery" in command:

        battery = psutil.sensors_battery()

        if battery:
            return f"Your battery is at {battery.percent}%."

        return "Battery information is unavailable."


    # Operating System

    elif "system" in command or "operating system" in command:

        os_name = platform.system()
        version = platform.version()

        return f"You are running {os_name}. Version: {version}."


    # CPU Information

    elif "cpu" in command:

        cpu = psutil.cpu_percent(interval=1)

        return f"Current CPU usage is {cpu}%."


    # RAM Information

    elif "ram" in command or "memory usage" in command:

        memory = psutil.virtual_memory()

        return f"RAM usage is {memory.percent}%. Available memory: {round(memory.available / (1024**3), 2)} GB."

    

    else:
        return "I cannot perform that desktop command yet."