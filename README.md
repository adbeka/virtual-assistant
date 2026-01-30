# virtual-assistant

Python voice virtual assistant powered by ElevenLabs text-to-speech.

## Setup

1) Create a Python virtual environment and install dependencies.
2) Create a `.env` file using the template below and add your ElevenLabs API key.

```
cp .env.example .env
```

Get an API key by creating an account at https://elevenlabs.io and generating a key in your profile.

## Install

```
pip install -r requirements.txt
```

## Usage

List voices (requires API key):

```
python app.py --list-voices
```

Speak a custom phrase:

```
python app.py --text "Hello from ElevenLabs"
```

Assistant mode (generates a short reply first):

```
python app.py --assistant
```

Specify a voice and output file:

```
python app.py --text "Testing" --voice-id <VOICE_ID> --out output/test.mp3
```

## Notes

- Audio is saved as an MP3 file in the `output` folder by default.
- To play the file, use your system's media player.