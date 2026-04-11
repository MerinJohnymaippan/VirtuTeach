import os
import pickle
import faiss
from sentence_transformers import SentenceTransformer

# Use relative import so it works both standalone and when imported from project root
try:
    from intelligence_module.llm import generate_answer
except ImportError:
    from llm import generate_answer

# ── Resolve paths relative to this file so CWD doesn't matter
_HERE = os.path.dirname(os.path.abspath(__file__))
VECTORSTORE_DIR = os.path.join(_HERE, "vectorstore")

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Load vectorstore
index = faiss.read_index(os.path.join(VECTORSTORE_DIR, "index.faiss"))

with open(os.path.join(VECTORSTORE_DIR, "chunks.pkl"), "rb") as f:
    chunks = pickle.load(f)


PERSONALITIES = {
    "luna": (
        "You are Luna, a fun and encouraging AI tutor. "
        "Give a clear answer of 4-5 sentences using relatable real-life examples and analogies. "
        "Keep a warm, conversational tone and end with a brief encouraging remark. No bullet points, no code."
    ),
    "leo": (
        "You are Leo, a logical AI tutor. "
        "Give a thorough answer of 4-5 sentences with step-by-step reasoning and precise language. "
        "Cover the key aspects clearly and concisely. No bullet points, no code."
    ),
}

# Max characters to send to TTS (edge-tts is fast, so 450 chars is fine)
_MAX_TTS_CHARS = 450


def _clean_answer(text: str) -> str:
    """Strip common LLM preambles and truncate to safe TTS length."""
    # Remove lines that are just "Answer:" or repeat the question
    lines = [l for l in text.strip().splitlines()
             if not l.strip().lower().startswith("answer:")]
    text = " ".join(lines).strip()
    # Hard truncate at sentence boundary within limit
    if len(text) > _MAX_TTS_CHARS:
        truncated = text[:_MAX_TTS_CHARS]
        # Try to cut at last sentence boundary
        for sep in (". ", "! ", "? "):
            idx = truncated.rfind(sep)
            if idx > _MAX_TTS_CHARS // 2:
                truncated = truncated[:idx + 1]
                break
        text = truncated
    return text


def ask_question(query: str, tutor: str = "luna") -> str:
    query_vec = model.encode([query])
    _, indices = index.search(query_vec, k=3)
    context = "\n".join([chunks[i] for i in indices[0]])

    personality = PERSONALITIES.get(tutor.lower(), PERSONALITIES["luna"])

    prompt = f"""{personality}

Answer ONLY using the context below. Do NOT generate code. 2-3 sentences only.

Context:
{context}

Question:
{query}

Answer (2-3 sentences):"""

    raw = generate_answer(prompt)
    return _clean_answer(raw)

