import os
import asyncio
import edge_tts

# ── Voice mapping: Luna = warm/encouraging, Leo = confident/analytical
VOICE_MAP = {
    "luna": "en-US-JennyNeural",      # warm, friendly female
    "leo":  "en-US-GuyNeural",        # measured, confident male
}
DEFAULT_VOICE = "en-US-JennyNeural"


def generate_voice(text: str, avatar: str, output_path: str) -> str:
    """
    Generate speech using Microsoft Edge TTS (free, <2 seconds, no API key).
    
    Parameters
    ----------
    text        : Text to speak.
    avatar      : 'luna' or 'leo' — selects the neural voice.
    output_path : Path to write the .mp3 output file.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    # edge-tts outputs mp3; rename the output path accordingly
    mp3_path = os.path.splitext(output_path)[0] + ".mp3"

    voice = VOICE_MAP.get(avatar.lower(), DEFAULT_VOICE)
    print(f"[TTS] Generating with voice '{voice}' for '{avatar}' ({len(text)} chars)…")

    async def _synthesize():
        communicate = edge_tts.Communicate(text=text, voice=voice)
        await communicate.save(mp3_path)

    # Run async synthesis in a new event loop (safe to call from any thread)
    asyncio.run(_synthesize())
    print(f"[TTS] Done → {mp3_path}")
    return mp3_path