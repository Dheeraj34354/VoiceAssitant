import os
import re
import sys
import time
import random
import webbrowser
import subprocess
import platform
import datetime as dt
from pathlib import Path
import urllib.parse

try:
    import speech_recognition as sr
except Exception as e:
    print("[ERROR] Could not import speech_recognition:", e)
    sys.exit(1)

try:
    import pyttsx3
except Exception as e:
    print("[ERROR] Could not import pyttsx3:", e)
    sys.exit(1)

ASSISTANT_NAME = "FRIDAY"
engine = pyttsx3.init()
voices = engine.getProperty("voices")
if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)  # female voice
engine.setProperty("rate", 170)
engine.setProperty("volume", 1.0)

WEBSITES = {
    "google": "https://www.google.com/",
    "youtube": "https://www.youtube.com/",
    "gmail": "https://mail.google.com/",
    "github": "https://github.com/",
    "wikipedia": "https://wikipedia.org/",
    "news": "https://news.google.com/",
}
JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "I would tell you a UDP joke, but you might not get it.",
    "Why did the computer show up at work late? It had a hard drive.",
    "There are 10 kinds of people: those who understand binary and those who don't.",
    "Why did the function stop calling? Because it had constant arguments!",
]
NOTES_FILE = Path.home() / "voice_assistant_notes.txt"
DOMAIN_RE = re.compile(r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b")

APP_PATHS = {
    "notepad": "notepad.exe",
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "edge": r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
}

def speak(text):
    print(f"ASSISTANT: {text}")
    try:
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("[TTS ERROR]", e)

def listen(timeout=3.0, phrase_time_limit=7.0, language="en-IN"):
    r = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=0.4)
            print("\n🎤 Listening...")
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except sr.WaitTimeoutError:
        return ""
    except Exception as e:
        print("[MIC ERROR]", e)
        return ""
    try:
        text = r.recognize_google(audio, language=language)
        print(f"👉 You said: {text}")
        return text.strip().lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't understand that.")
        return ""
    except sr.RequestError:
        speak("Sorry, my speech service is down.")
        return ""

def open_app(app_name):
    app_name = app_name.strip().lower()
    system = platform.system().lower()
    exe = APP_PATHS.get(app_name)
    if exe:
        try:
            if system == "windows":
                if exe.endswith(".exe") and os.path.exists(exe):
                    subprocess.Popen([exe], shell=False)
                else:
                    os.startfile(exe)
            elif system == "darwin":
                subprocess.Popen(["open", "-a", app_name])
            else:
                subprocess.Popen([app_name])
            speak(f"Opening {app_name}")
            return True
        except Exception as e:
            print("[OPEN ERROR]", e)
            speak(f"Sorry, I couldn't open {app_name}")
            return False
    else:
        # Try direct launch by name
        try:
            if system == "windows":
                os.startfile(app_name)
            elif system == "darwin":
                subprocess.Popen(["open", "-a", app_name])
            else:
                subprocess.Popen([app_name])
            speak(f"Opening {app_name}")
            return True
        except Exception as e:
            print("[OPEN ERROR]", e)
            speak(f"Sorry, I don't know how to open {app_name}")
            return False

def open_website(keyword_or_url):
    target = WEBSITES.get(keyword_or_url)
    if target:
        webbrowser.open(target)
        speak(f"Opening {keyword_or_url} in your browser.")
        return True
    if DOMAIN_RE.search(keyword_or_url):
        url = keyword_or_url
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        speak(f"Opening {keyword_or_url}.")
        return True
    q = urllib.parse.quote(keyword_or_url)
    webbrowser.open(f"https://www.google.com/search?q={q}")
    speak(f"Here are results for {keyword_or_url}.")
    return True

def tell_time():
    time_str = dt.datetime.now().strftime("%I:%M %p").lstrip("0")
    speak(f"The time is {time_str}")

def tell_date():
    date_str = dt.datetime.now().strftime("%A, %d %B %Y")
    speak(f"Today is {date_str}")

def tell_joke():
    speak(random.choice(JOKES))

def add_note(text):
    text = text.strip()
    if not text:
        speak("What should I note?")
        follow = listen()
        if follow:
            text = follow
        else:
            speak("Okay, skipping the note.")
            return
    try:
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            timestamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
            f.write(f"[{timestamp}] {text}\n")
        speak("Noted.")
    except Exception as e:
        print("[NOTES ERROR]", e)
        speak("Sorry, I couldn't save the note.")

def read_notes():
    if not NOTES_FILE.exists():
        speak("You have no notes yet.")
        return
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            speak("Your notes file is empty.")
            return
        speak("Here are your notes.")
        print("\n--- NOTES ---\n" + content + "\n--------------\n")
        lines = content.splitlines()
        to_read = "; ".join([ln.split("] ", 1)[-1] for ln in lines[:5]])
        speak(to_read)
    except Exception as e:
        print("[NOTES ERROR]", e)
        speak("Sorry, I couldn't read the notes.")

def clear_notes():
    try:
        if NOTES_FILE.exists():
            NOTES_FILE.unlink()
        speak("All notes cleared.")
    except Exception as e:
        print("[NOTES ERROR]", e)
        speak("Sorry, I couldn't clear the notes.")

def show_help():
    speak("Here are some things you can say. I've printed the list to your screen, too.")
    help_text = r"""
Supported voice commands (examples):
- "help" — List commands.
- "time" / "what's the time" — Speak current time.
- "date" / "what's the date" — Speak today's date.
- "tell me a joke" / "joke" — Hear a quick joke.
- "open notepad" / "open calculator" / "open paint" — Open common apps.
- "open chrome" / "open edge" — Launch a browser app (if installed).
- "open youtube" / "open wikipedia" / "open github" — Open popular sites.
- "open <domain>" — e.g., "open example.com" opens that website.
- "search for <query>" — Google search in browser.
- "news" — Opens a news page in your browser.
- "take note <text>" / "note that <text>" / "remember <text>" — Save a note.
- "read notes" / "show notes" — Read back recent notes (also printed).
- "clear notes" — Delete all saved notes.
- "exit" / "quit" / "stop" — Close the assistant.
"""
    print(help_text)

def parse_and_execute(text):
    if not text:
        return True
    if any(k in text for k in ["exit", "quit", "stop", "goodbye", "bye"]):
        speak("Goodbye!")
        return False
    if "help" in text or "what can you do" in text:
        show_help()
        return True
    if "time" in text and not ("timer" in text):
        tell_time()
        return True
    if "date" in text or ("day" in text and "today" in text):
        tell_date()
        return True
    if "joke" in text:
        tell_joke()
        return True
    if any(k in text for k in ["take note", "note that", "remember that", "remember this", "add note"]):
        for k in ["take note", "note that", "remember that", "remember this", "add note"]:
            if k in text:
                after = text.split(k, 1)[-1].strip()
                add_note(after)
                return True
        add_note("")
        return True
    if any(k in text for k in ["read notes", "show notes", "read my notes", "show my notes"]):
        read_notes()
        return True
    if any(k in text for k in ["clear notes", "delete notes", "erase notes"]):
        clear_notes()
        return True
    if "news" in text or "headlines" in text:
        open_website("news")
        return True
    if text.startswith("open "):
        query = text.split("open ", 1)[1].strip()
        if "." not in query and " " not in query:
            if open_app(query):
                return True
        open_website(query)
        return True
    if "search for " in text:
        query = text.split("search for ", 1)[1].strip()
        if not query:
            speak("What should I search for?")
            follow = listen()
            if follow:
                query = follow
            else:
                speak("Skipping the search.")
                return True
        q = urllib.parse.quote(query)
        webbrowser.open(f"https://www.google.com/search?q={q}")
        speak(f"Here are results for {query}.")
        return True
    for key in WEBSITES:
        if key in text:
            open_website(key)
            return True
    # YouTube/Spotify play
    if "play" in text and "youtube" in text:
        search = text.replace("play", "").replace("on youtube", "").strip()
        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(search)}"
        webbrowser.open(url)
        speak(f"Playing {search} on YouTube")
        return True
    if "play" in text and "spotify" in text:
        search = text.replace("play", "").replace("on spotify", "").strip()
        url = f"https://open.spotify.com/search/{urllib.parse.quote(search)}"
        webbrowser.open(url)
        speak(f"Playing {search} on Spotify")
        return True
    if "play" in text:
        search = text.replace("play", "").strip()
        webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(search)}")
        speak(f"Searching {search}")
        return True
    # Fallback: search on Google
    q = urllib.parse.quote(text)
    webbrowser.open(f"https://www.google.com/search?q={q}")
    speak("I wasn't sure, so I searched the web.")
    return True

def greet():
    hour = dt.datetime.now().hour
    if 5 <= hour < 12:
        part = "morning"
    elif 12 <= hour < 17:
        part = "afternoon"
    elif 17 <= hour < 22:
        part = "evening"
    else:
        part = "night"
    speak(f"Good {part}! I am {ASSISTANT_NAME}. Say 'help' to hear what I can do.")

def run_assistant():
    greet()
    keep_listening = True
    while keep_listening:
        text = listen()
        if text is None:
            time.sleep(0.2)
            continue
        keep_listening = parse_and_execute(text)

if __name__ == "__main__":
    try:
        run_assistant()
    except KeyboardInterrupt:
        print("\n[Interrupted]")
        try:
            speak("Goodbye!")
        except Exception:
            pass