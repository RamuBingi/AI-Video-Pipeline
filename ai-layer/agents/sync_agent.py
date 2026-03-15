import logging
import os
import tempfile
from typing import List

from agents.base_agent import BaseAgent, AgentError

logger = logging.getLogger(__name__)


class SyncAgent(BaseAgent):
    """
    Stage 7 — Sync Subtitles.
    Generates an SRT subtitle file aligned to audio durations.
    """

    def run(self, input_data: dict) -> dict:
        script = input_data.get("script", {})
        audio_durations = input_data.get("audio_durations", [])
        work_dir = input_data.get("work_dir", tempfile.mkdtemp())

        scenes = script.get("scenes", [])
        if not scenes:
            raise AgentError("Script has no scenes")

        if not audio_durations:
            # Fall back to script-specified durations
            audio_durations = [scene["duration_seconds"] for scene in scenes]

        srt_content = self._generate_srt(scenes, audio_durations)
        srt_path = os.path.join(work_dir, "subtitles.srt")

        with open(srt_path, "w", encoding="utf-8") as f:
            f.write(srt_content)

        srt_lines = len([l for l in srt_content.split("\n") if l.strip().isdigit()])
        logger.info(f"Generated SRT with {srt_lines} entries: {srt_path}")

        return {"srt_path": srt_path, "srt_content": srt_content, "srt_line_count": srt_lines}

    def _generate_srt(self, scenes: List[dict], durations: List[float]) -> str:
        lines = []
        current_time = 0.0

        for i, (scene, duration) in enumerate(zip(scenes, durations), start=1):
            start_ts = self._format_timestamp(current_time)
            end_ts = self._format_timestamp(current_time + duration)
            subtitle_text = scene.get("subtitle_text", scene.get("narration", ""))

            # Wrap long lines (max 42 chars per line, 2 lines max)
            wrapped = self._wrap_text(subtitle_text, max_chars=42, max_lines=2)

            lines.append(str(i))
            lines.append(f"{start_ts} --> {end_ts}")
            lines.append(wrapped)
            lines.append("")  # Blank line between entries

            current_time += duration

        return "\n".join(lines)

    @staticmethod
    def _format_timestamp(seconds: float) -> str:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds % 1) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    @staticmethod
    def _wrap_text(text: str, max_chars: int = 42, max_lines: int = 2) -> str:
        words = text.split()
        lines = []
        current_line = ""

        for word in words:
            if len(current_line) + len(word) + 1 <= max_chars:
                current_line = (current_line + " " + word).strip()
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
                if len(lines) >= max_lines:
                    break

        if current_line and len(lines) < max_lines:
            lines.append(current_line)

        return "\n".join(lines[:max_lines])
