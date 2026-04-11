import os
import sys
import uuid
import traceback
import threading
import time

from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO, emit

# ── Ensure intelligence_module can resolve its own siblings
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "intelligence_module"))

from intelligence_module.chatbot import ask_question
from voice_cloning.tts_engine import generate_voice

app = Flask(__name__, static_folder="static")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

# Ensure audio output folder exists
AUDIO_FOLDER = os.path.join("static", "audio")
os.makedirs(AUDIO_FOLDER, exist_ok=True)


# ── Serve index.html at root
@app.route("/")
def serve_index():
    return send_from_directory(".", "index.html")


# ── Serve any other HTML / JS / CSS / asset files from project root
@app.route("/<path:filename>")
def serve_static(filename):
    return send_from_directory(".", filename)


# ── Progress pinger: emits a "still working" status every 6s during slow TTS
def _ping_progress(sid, stop_event):
    steps = [
        "Asking AI tutor…",
        "Synthesizing voice — this takes 30–90s on CPU, please wait…",
        "Still generating voice, almost there…",
        "Voice synthesis in progress…",
        "Nearly done, hang tight…",
    ]
    idx = 0
    while not stop_event.is_set():
        time.sleep(6)
        if not stop_event.is_set():
            msg = steps[min(idx, len(steps) - 1)]
            socketio.emit("lesson_status", {"status": "generating", "message": msg}, to=sid)
            idx += 1


# =========================================
# 🎓 START LESSON  (RAG → TTS → audio URL)
# =========================================
@socketio.on("request_lesson")
def handle_lesson(data):
    topic = data.get("topic", "Artificial Intelligence")
    tutor = data.get("tutor", "Luna")
    sid   = request.sid          # capture before spawning threads

    print(f"📘 Lesson Requested: {topic} | Tutor: {tutor}")
    emit("lesson_status", {"status": "generating", "message": "Generating lesson…"})

    stop = threading.Event()
    threading.Thread(target=_ping_progress, args=(sid, stop), daemon=True).start()

    try:
        lesson_text = ask_question(topic, tutor=tutor)
        print(f"📝 Lesson ({len(lesson_text)} chars): {lesson_text[:100]}")

        emit("lesson_status", {"status": "generating", "message": "Synthesizing voice…"})
        filename    = f"{uuid.uuid4()}.mp3"
        output_path = os.path.join(AUDIO_FOLDER, filename)
        actual_path = generate_voice(text=lesson_text, avatar=tutor.lower(), output_path=output_path)
        # edge-tts always writes .mp3 — use the actual filename returned
        audio_file  = os.path.basename(actual_path)

        stop.set()
        emit("tutor_response", {
            "audio": "/static/audio/" + audio_file,
            "text":  lesson_text,
            "tutor": tutor,
        })

    except Exception as e:
        stop.set()
        print(f"❌ Lesson error: {e}")
        traceback.print_exc()
        emit("lesson_error", {"message": str(e)})


# =========================================
# 💬 DOUBT / CHATBOT  (question → TTS → audio)
# =========================================
@socketio.on("ask_doubt")
def handle_doubt(data):
    question = data.get("question", "")
    tutor    = data.get("tutor", "Luna")
    sid      = request.sid

    print(f"❓ Doubt: {question} | Tutor: {tutor}")
    emit("lesson_status", {"status": "generating", "message": "Thinking…"})

    stop = threading.Event()
    threading.Thread(target=_ping_progress, args=(sid, stop), daemon=True).start()

    try:
        answer_text = ask_question(question, tutor=tutor)
        print(f"💬 Answer ({len(answer_text)} chars): {answer_text[:100]}")

        emit("lesson_status", {"status": "generating", "message": "Synthesizing voice…"})
        filename    = f"{uuid.uuid4()}.mp3"
        output_path = os.path.join(AUDIO_FOLDER, filename)
        actual_path = generate_voice(text=answer_text, avatar=tutor.lower(), output_path=output_path)
        audio_file  = os.path.basename(actual_path)

        stop.set()
        emit("doubt_audio", {
            "audio": "/static/audio/" + audio_file,
            "text":  answer_text,
            "tutor": tutor,
        })

    except Exception as e:
        stop.set()
        print(f"❌ Doubt error: {e}")
        traceback.print_exc()
        emit("lesson_error", {"message": str(e)})


# =========================================
# 👋 GREETING  (auto-spoken when page loads)
# =========================================
_GREETINGS = {
    "luna": [
        "Hey there! I'm Luna, your friendly AI tutor. Click 'Start Lesson' whenever you're ready and I'll walk you through everything step by step!",
        "Hi! Luna here — excited to learn with you today. Hit 'Start Lesson' to kick things off!",
        "Hello! I'm Luna. Ready to dive in? Just click 'Start Lesson' and let's explore together!",
    ],
    "leo": [
        "Hello! I'm Leo, your AI tutor. When you're ready, click 'Start Lesson' and we'll get straight to the point.",
        "Hey! Leo here. Let's make this session efficient and insightful — click 'Start Lesson' to begin.",
        "Good to see you! I'm Leo. Click 'Start Lesson' and I'll break the topic down clearly for you.",
    ],
}

@socketio.on("request_greeting")
def handle_greeting(data):
    import random
    tutor = data.get("tutor", "Luna")
    key   = tutor.lower()
    lines = _GREETINGS.get(key, _GREETINGS["luna"])
    text  = random.choice(lines)

    print(f"👋 Greeting for {tutor}: {text[:60]}…")
    try:
        filename    = f"greet_{uuid.uuid4()}.mp3"
        output_path = os.path.join(AUDIO_FOLDER, filename)
        actual_path = generate_voice(text=text, avatar=key, output_path=output_path)
        audio_file  = os.path.basename(actual_path)
        emit("greeting_audio", {
            "audio": "/static/audio/" + audio_file,
            "text":  text,
            "tutor": tutor,
        })
    except Exception as e:
        print(f"❌ Greeting error: {e}")
        # Silently fail — greeting is optional, don't break the page


if __name__ == "__main__":
    print("🚀 VirtuTeach server running at http://localhost:5000")
    socketio.run(app, port=5000, debug=False)