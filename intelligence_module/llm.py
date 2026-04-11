import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "phi"


def generate_answer(prompt: str) -> str:
    """
    Send a prompt to the locally-running Ollama server via HTTP REST API.
    Using the REST API avoids any PATH / subprocess issues on Windows.
    """
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 256,   # keep answers short & fast
                }
            },
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip()

    except requests.exceptions.ConnectionError:
        return (
            "⚠️ Ollama is not running. Please start it with: ollama serve"
        )
    except requests.exceptions.Timeout:
        return "⚠️ The AI model took too long to respond. Please try again."
    except Exception as e:
        return f"⚠️ LLM error: {e}"
