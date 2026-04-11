import asyncio
import edge_tts
import json

async def main():
    communicate = edge_tts.Communicate("Hello, testing visemes.", "en-US-GuyNeural")
    events = []
    async for chunk in communicate.stream():
        if chunk["type"] != "audio":
            events.append(chunk)

    with open("test_output.json", "w") as f:
        json.dump(events, f, indent=2)

asyncio.run(main())
