"""
Audio generation utilities using TTS providers.
Supports ElevenLabs, OpenAI TTS, and Google Cloud TTS.
"""
import logging
import os
import tempfile
from typing import Optional

logger = logging.getLogger(__name__)


def get_audio_duration(file_path: str) -> float:
    """Get duration of an audio file in seconds using ffprobe."""
    import subprocess
    import json

    result = subprocess.run(
        [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            file_path,
        ],
        capture_output=True, text=True, check=True,
    )
    data = json.loads(result.stdout)
    return float(data["format"].get("duration", 0))


def generate_audio_elevenlabs(narration: str, language: str, output_path: str) -> float:
    """
    Generate TTS audio using ElevenLabs API.
    Returns the duration in seconds.
    """
    import httpx

    api_key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not api_key:
        raise ValueError("ELEVENLABS_API_KEY not set")

    # Default voice — configure per language as needed
    voice_id = "21m00Tcm4TlvDq8ikWAM"  # Rachel (English)

    response = httpx.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={
            "text": narration,
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        },
        timeout=60,
    )
    response.raise_for_status()

    with open(output_path, "wb") as f:
        f.write(response.content)

    return get_audio_duration(output_path)


def generate_audio_openai(narration: str, language: str, output_path: str) -> float:
    """
    Generate TTS audio using OpenAI TTS API.
    Returns the duration in seconds.
    """
    from openai import OpenAI

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", ""))
    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=narration,
        response_format="mp3",
    )
    response.stream_to_file(output_path)
    return get_audio_duration(output_path)


def generate_audio_google(narration: str, language: str, output_path: str) -> float:
    """
    Generate TTS audio using Google Cloud Text-to-Speech API.
    Returns the duration in seconds.
    Requires GOOGLE_APPLICATION_CREDENTIALS environment variable.
    """
    try:
        from google.cloud import texttospeech
    except ImportError:
        raise ImportError("google-cloud-texttospeech package not installed. Add it to requirements.txt")

    client = texttospeech.TextToSpeechClient()

    synthesis_input = texttospeech.SynthesisInput(text=narration)
    voice = texttospeech.VoiceSelectionParams(
        language_code=language,
        ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL,
    )
    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3
    )

    response = client.synthesize_speech(
        input=synthesis_input, voice=voice, audio_config=audio_config
    )

    with open(output_path, "wb") as f:
        f.write(response.audio_content)

    return get_audio_duration(output_path)
