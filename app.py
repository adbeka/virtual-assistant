import argparse
import datetime as dt
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

BASE_URL = "https://api.elevenlabs.io/v1"
DEFAULT_VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel
DEFAULT_MODEL_ID = "eleven_multilingual_v2"


def load_api_key() -> str:
    load_dotenv()
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "Missing ELEVENLABS_API_KEY. Create a .env file or export the variable."
        )
    return api_key


def get_headers(api_key: str) -> Dict[str, str]:
    return {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }


def list_voices(api_key: str) -> List[Dict[str, Any]]:
    response = requests.get(f"{BASE_URL}/voices", headers=get_headers(api_key), timeout=30)
    response.raise_for_status()
    payload = response.json()
    return payload.get("voices", [])


def generate_reply(user_text: str) -> str:
    lower = user_text.strip().lower()
    if not lower:
        return "Please say something so I can help."
    if "time" in lower:
        return dt.datetime.now().strftime("The current time is %I:%M %p.")
    if "date" in lower or "day" in lower:
        return dt.datetime.now().strftime("Today is %A, %B %d, %Y.")
    if "your name" in lower or "who are you" in lower:
        return "I'm your ElevenLabs demo assistant."
    return f"You said: {user_text.strip()}"


def text_to_speech(
    api_key: str,
    text: str,
    voice_id: str,
    model_id: str,
    output_path: Path,
    stability: float = 0.5,
    similarity_boost: float = 0.75,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    url = f"{BASE_URL}/text-to-speech/{voice_id}"
    body = {
        "text": text,
        "model_id": model_id,
        "voice_settings": {
            "stability": stability,
            "similarity_boost": similarity_boost,
        },
    }
    response = requests.post(url, headers=get_headers(api_key), data=json.dumps(body), timeout=60)
    response.raise_for_status()
    output_path.write_bytes(response.content)
    return output_path


def resolve_voice_id(api_key: str, voice_id: Optional[str]) -> str:
    if voice_id:
        return voice_id
    try:
        voices = list_voices(api_key)
        if voices:
            return voices[0].get("voice_id", DEFAULT_VOICE_ID)
    except requests.RequestException:
        pass
    return DEFAULT_VOICE_ID


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ElevenLabs voice virtual assistant")
    parser.add_argument("--text", help="Text to synthesize")
    parser.add_argument("--assistant", action="store_true", help="Generate a reply before TTS")
    parser.add_argument("--voice-id", help="ElevenLabs voice ID")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="ElevenLabs model ID")
    parser.add_argument(
        "--out",
        default=None,
        help="Output audio file path (default: output/<timestamp>.mp3)",
    )
    parser.add_argument("--list-voices", action="store_true", help="List available voices")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    api_key = load_api_key()

    if args.list_voices:
        voices = list_voices(api_key)
        if not voices:
            print("No voices available.")
            return
        for voice in voices:
            print(f"{voice.get('name')}\t{voice.get('voice_id')}")
        return

    if args.text:
        user_text = args.text
    else:
        user_text = input("Say something: ").strip()

    if args.assistant:
        speak_text = generate_reply(user_text)
        print(f"Assistant: {speak_text}")
    else:
        speak_text = user_text

    voice_id = resolve_voice_id(api_key, args.voice_id)

    if args.out:
        output_path = Path(args.out)
    else:
        timestamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        output_path = Path("output") / f"speech-{timestamp}.mp3"

    result = text_to_speech(
        api_key=api_key,
        text=speak_text,
        voice_id=voice_id,
        model_id=args.model_id,
        output_path=output_path,
    )

    print(f"Saved audio to: {result}")


if __name__ == "__main__":
    main()
