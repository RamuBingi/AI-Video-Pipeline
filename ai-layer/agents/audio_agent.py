import logging
import os
import tempfile

from agents.base_agent import BaseAgent, AgentError
from tools.audio_tools import generate_audio_elevenlabs, generate_audio_openai, generate_audio_google

logger = logging.getLogger(__name__)


class AudioAgent(BaseAgent):
    """
    Stage 6 — Generate Voice Audio.
    Generates TTS audio per scene narration using the configured provider.
    """

    def run(self, input_data: dict) -> dict:
        script = input_data.get("script", {})
        pipeline_config = input_data.get("config", {})
        audio_tool = pipeline_config.get("audio_tool", "elevenlabs")
        language = pipeline_config.get("language", "en")
        work_dir = input_data.get("work_dir", tempfile.mkdtemp(prefix="audio_pipeline_"))

        scenes = script.get("scenes", [])
        if not scenes:
            raise AgentError("Script has no scenes")

        audio_paths = []
        audio_durations = []

        for scene in scenes:
            scene_num = scene["scene_number"]
            narration = scene["narration"]
            output_path = os.path.join(work_dir, f"audio_{scene_num:02d}.mp3")

            if audio_tool == "elevenlabs":
                duration = generate_audio_elevenlabs(narration, language, output_path)
            elif audio_tool == "openai_tts":
                duration = generate_audio_openai(narration, language, output_path)
            elif audio_tool == "google_tts":
                duration = generate_audio_google(narration, language, output_path)
            else:
                raise AgentError(f"Unknown audio_tool: {audio_tool}")

            audio_paths.append(output_path)
            audio_durations.append(duration)
            logger.info(f"Generated audio for scene {scene_num}: {duration:.1f}s")

        return {
            "audio_paths": audio_paths,
            "audio_durations": audio_durations,
            "audio_tool_used": audio_tool,
        }
