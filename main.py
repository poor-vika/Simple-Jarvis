import speech_recognition as sr
import pyttsx3

from google import genai

client = genai.Client(api_key="AQ.Ab8RN6KCwXITQ4yXdM2EcdpwoDxrykdO2HCVfN3OUPqBaSMPtw")

engine = pyttsx3.init()


def speak(text):

    print("JARVIS:", text)

    engine.say(text)

    engine.runAndWait()


def listen():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:

        print("Listening...")

        recognizer.adjust_for_ambient_noise(source)

        audio = recognizer.listen(source)

    try:

        command = recognizer.recognize_google(audio)

        print("You:", command)

        return command

    except:

        return ""


speak("Hello. I am JARVIS. How can I help you?")


while True:

    command = listen()

    if command == "":
        continue

    if "stop" in command.lower():

        speak("Shutting down. Goodbye.")

        break

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=command
    )

    speak(response.text)