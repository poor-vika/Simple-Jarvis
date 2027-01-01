// VOICE RECOGNITION
function setJarvisState(state) {
    const core = document.getElementById("jarvisCore");

    core.className = "jarvis-core " + state;

    document.getElementById("status").innerText =
        state.toUpperCase();
}


// SPEECH RECOGNITION

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;

let recognition;

let wakeWordMode = true;
let waitingForCommand = false;
let voiceSessionActive = false;
let recognitionAvailable = false;


if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.continuous = true;
    recognition.lang = "en-US";
    recognition.interimResults = true;

    recognitionAvailable = true;


    recognition.onstart = function() {
        setJarvisState("listening");
    };


    // WAKE WORD AND COMMAND DETECTION

    recognition.onresult = function(event) {

        let transcript = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
        }

        transcript = transcript.toLowerCase().trim();


        // DETECT JARVIS

        if (wakeWordMode && /\bjarvis\b/i.test(transcript)) {

            wakeWordMode = false;
            waitingForCommand = true;
            voiceSessionActive = true;

            recognition.stop();

            speak("Yes, how can I help you?");

            setTimeout(function() {
                startListening();
            }, 1800);

            return;
        }


        // LISTEN FOR USER COMMAND
        if (waitingForCommand && event.results[event.results.length - 1].isFinal) {
            if (transcript === "jarvis" || transcript === "hey jarvis") {
                return;
            }
            waitingForCommand = false;
            document.getElementById("message").value = transcript;
            recognition.stop();
            sendMessage();
        }
    };


    recognition.onerror = function(event) {

        console.log("Speech recognition error:", event.error);

        if (event.error === "not-allowed" ||
            event.error === "service-not-allowed") {

            document.getElementById("status").innerText =
                "MICROPHONE PERMISSION REQUIRED";
        }
    };


    recognition.onend = function() {

        if (wakeWordMode) {

            setTimeout(function() {
                startListening();
            }, 500);

        }

    };

} else {

    alert("Please use Google Chrome for JARVIS voice recognition.");

}


// START LISTENING

function startListening() {

    if (!recognition || !recognitionAvailable) {
        return;
    }

    try {
        recognition.start();
    }

    catch(error) {
        console.log("Recognition is already running.");
    }

}


// AUTOMATIC WAKE WORD MODE

function enableWakeWord() {

    wakeWordMode = true;
    waitingForCommand = false;

    startListening();

}


// TEXT TO SPEECH

let jarvisVoice = null;

function loadVoices() {

    const voices = window.speechSynthesis.getVoices();

    jarvisVoice = voices.find(voice =>
        voice.name.includes("Microsoft Zira")
    );

    if (!jarvisVoice) {
        jarvisVoice = voices.find(voice =>
            voice.lang === "en-US"
        );
    }

}

window.speechSynthesis.onvoiceschanged = loadVoices;

loadVoices();


// SPEAK

function speak(text) {

    window.speechSynthesis.cancel();

    let speech = new SpeechSynthesisUtterance(text);

    speech.lang = "en-US";
    speech.rate = 1;
    speech.pitch = 1;
    speech.volume = 1;

    if (jarvisVoice) {
        speech.voice = jarvisVoice;
    }

    speech.onstart = function() {
        setJarvisState("speaking");
    };

    speech.onend = function() {

        setJarvisState("idle");

        // Return to wake-word listening after a voice command

        if (voiceSessionActive && !waitingForCommand) {

            voiceSessionActive = false;

            wakeWordMode = true;

            setTimeout(function() {
                startListening();
            }, 500);

        }

    };

    window.speechSynthesis.speak(speech);

}


// SEND MESSAGE TO GEMINI

async function sendMessage() {

    let input = document.getElementById("message");

    let chatbox = document.getElementById("chatbox");

    let status = document.getElementById("status");

    let question = input.value.trim();

    if (question === "") {
        return;
    }

    chatbox.innerHTML +=
        `<p><b>You:</b> ${escapeHTML(question)}</p>`;

    input.value = "";

    setJarvisState("thinking");

    try {

        let response = await fetch("/ask", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: question
            })

        });

        let data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Something went wrong");
        }

        chatbox.innerHTML +=
            `<p><b>JARVIS:</b> ${escapeHTML(data.response)}</p>`;

        chatbox.scrollTop = chatbox.scrollHeight;

        speak(data.response);

    }

    catch (error) {

        chatbox.innerHTML +=
            `<p><b>Error:</b> ${escapeHTML(error.message)}</p>`;

        status.innerText = "SYSTEM ERROR";

        if (voiceSessionActive) {
            voiceSessionActive = false;
            wakeWordMode = true;
            startListening();
        }

    }

}


// PREVENT HTML INJECTION

function escapeHTML(text) {

    const element = document.createElement("div");

    element.textContent = text;

    return element.innerHTML;

}


// ENTER KEY SUPPORT

document.getElementById("message").addEventListener(
    "keydown",
    function(event) {

        if (event.key === "Enter") {
            sendMessage();
        }

    }
);


// LOAD PREVIOUS CONVERSATIONS

async function loadHistory() {

    let chatbox = document.getElementById("chatbox");

    try {

        let response = await fetch("/history");

        let messages = await response.json();

        chatbox.innerHTML = "";

        messages.forEach(function(item) {

            let name = item.role === "user" ? "You" : "JARVIS";

            chatbox.innerHTML +=
                `<p><b>${name}:</b> ${escapeHTML(item.message)}</p>`;

        });

        chatbox.scrollTop = chatbox.scrollHeight;

    }

    catch(error) {

        console.log("Unable to load chat history");

    }

}


// CHECK REMINDERS

let reminderCheckRunning = false;

function checkReminders() {

    if (reminderCheckRunning) {
        return;
    }

    reminderCheckRunning = true;

    fetch("/check_reminders")
        .then(response => response.json())
        .then(reminders => {

            reminders.forEach(reminder => {

                const message = "Reminder! " + reminder.task;

                speak(message);

            });

        })
        .catch(error => {
            console.error("Reminder error:", error);
        })
        .finally(() => {
            reminderCheckRunning = false;
        });

}


// INITIALIZE JARVIS

window.addEventListener("DOMContentLoaded", function() {

    loadHistory();

    checkReminders();

    // Automatically start listening

    enableWakeWord();

    // Check reminders every 10 seconds

    setInterval(checkReminders, 10000);

});
