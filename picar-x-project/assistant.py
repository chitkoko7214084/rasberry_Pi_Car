"""
Voice + LLM assistant loop for PiCar-X.

Listens for speech, sends the transcript to a configurable LLM provider
(OpenAI, Gemini, Grok, or a local Ollama model), speaks the response back,
and optionally executes simple drive commands if the LLM response contains
them (e.g. "MOVE: forward 1s").

Configure provider/keys in .env (see .env.example).
"""

import os
import re
import time

import requests
import speech_recognition as sr
import pyttsx3
from dotenv import load_dotenv

try:
    from picarx import Picarx
except ImportError:
    Picarx = None

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
SYSTEM_PROMPT = (
    "You are the voice assistant for a small robot car called PiCar-X. "
    "Keep responses short and conversational (1-3 sentences) since they will be "
    "spoken aloud. If the user asks you to move, optionally include a line at the "
    "end exactly like 'MOVE: forward 1s' or 'MOVE: backward 0.5s' or 'MOVE: stop' "
    "so the robot can act on it."
)

_tts_engine = pyttsx3.init()
_recognizer = sr.Recognizer()


def listen():
    """Capture audio from the microphone and return the transcribed text, or None."""
    with sr.Microphone() as source:
        print("Listening...")
        _recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = _recognizer.listen(source, timeout=5, phrase_time_limit=8)

    try:
        text = _recognizer.recognize_google(audio)
        print(f"Heard: {text}")
        return text
    except sr.UnknownValueError:
        print("Could not understand audio.")
        return None
    except sr.RequestError as e:
        print(f"STT service error: {e}")
        return None


def speak(text):
    print(f"Assistant: {text}")
    _tts_engine.say(text)
    _tts_engine.runAndWait()


def _call_openai(prompt):
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _call_gemini(prompt):
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    resp = requests.post(
        url,
        json={"contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\nUser: {prompt}"}]}]},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


def _call_grok(prompt):
    api_key = os.getenv("GROK_API_KEY")
    model = os.getenv("GROK_MODEL", "grok-2-latest")
    resp = requests.post(
        "https://api.x.ai/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def _call_ollama(prompt):
    host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3")
    resp = requests.post(
        f"{host}/api/generate",
        json={"model": model, "prompt": f"{SYSTEM_PROMPT}\n\nUser: {prompt}", "stream": False},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["response"]


_PROVIDERS = {
    "openai": _call_openai,
    "gemini": _call_gemini,
    "grok": _call_grok,
    "ollama": _call_ollama,
}


def ask_llm(prompt):
    handler = _PROVIDERS.get(LLM_PROVIDER)
    if handler is None:
        raise ValueError(f"Unknown LLM_PROVIDER '{LLM_PROVIDER}'. Options: {list(_PROVIDERS)}")
    return handler(prompt)


_MOVE_PATTERN = re.compile(r"MOVE:\s*(forward|backward|stop)\s*([\d.]*)s?", re.IGNORECASE)


def execute_move_command(px, response_text):
    """Looks for a 'MOVE: <action> <seconds>' instruction in the LLM response and runs it."""
    match = _MOVE_PATTERN.search(response_text)
    if not match or px is None:
        return

    action, duration_str = match.group(1).lower(), match.group(2)
    duration = float(duration_str) if duration_str else 1.0

    print(f"Executing move: {action} for {duration}s")
    if action == "forward":
        px.forward(30)
        time.sleep(duration)
        px.stop()
    elif action == "backward":
        px.backward(30)
        time.sleep(duration)
        px.stop()
    elif action == "stop":
        px.stop()


def run():
    px = Picarx() if Picarx else None
    print(f"PiCar-X voice assistant ready (LLM provider: {LLM_PROVIDER}). Ctrl+C to quit.")

    try:
        while True:
            text = listen()
            if not text:
                continue

            if text.strip().lower() in ("quit", "exit", "stop listening"):
                print("Shutting down assistant.")
                break

            try:
                response = ask_llm(text)
            except Exception as e:
                speak("Sorry, I had trouble reaching my brain just now.")
                print(f"LLM error: {e}")
                continue

            execute_move_command(px, response)
            clean_response = _MOVE_PATTERN.sub("", response).strip()
            speak(clean_response)

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        if px:
            px.stop()


if __name__ == "__main__":
    run()
