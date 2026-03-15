import json
import logging

from agents.base_agent import BaseAgent, AgentError
from chains.validation_chain import build_validation_chain
from config import config

logger = logging.getLogger(__name__)


class ValidationAgent(BaseAgent):
    """
    Stage 9 — Validate the final video using LLM-based QA.
    Returns pass/fail with detailed reasons and failed stage suggestion.
    """

    def run(self, input_data: dict) -> dict:
        script = input_data.get("script", {})
        srt_content = input_data.get("srt_content", "")
        final_video_path = input_data.get("final_video_path", "")

        # Get video metadata via ffprobe
        metadata = self._get_video_metadata(final_video_path)

        chain = build_validation_chain(config.llm_model)
        result = chain.invoke({
            "script_json": json.dumps(script),
            "srt_content": srt_content,
            "video_duration_seconds": metadata.get("duration", 0),
            "resolution": metadata.get("resolution", "unknown"),
            "has_audio": str(metadata.get("has_audio", False)),
        })

        raw = result.get("text", result) if hasattr(result, "get") else str(result)

        try:
            validation_result = json.loads(raw)
        except json.JSONDecodeError:
            import re
            match = re.search(r"\{.*\}", str(raw), re.DOTALL)
            if match:
                validation_result = json.loads(match.group())
            else:
                raise AgentError(f"Validation LLM returned non-JSON: {str(raw)[:200]}")

        passed = validation_result.get("passed", False)
        failed_stage = validation_result.get("failed_stage_suggestion")

        logger.info(f"Validation result: {'PASS' if passed else 'FAIL'} — {failed_stage}")

        if not passed:
            raise AgentError(
                f"Video validation failed. Suggested retry stage: {failed_stage}. "
                f"Details: {json.dumps(validation_result.get('checks', []))}"
            )

        return {"validation_passed": True, "validation_result": validation_result}

    def _get_video_metadata(self, video_path: str) -> dict:
        if not video_path:
            return {"duration": 0, "resolution": "unknown", "has_audio": False}
        try:
            import ffmpeg
            probe = ffmpeg.probe(video_path)
            video_streams = [s for s in probe["streams"] if s["codec_type"] == "video"]
            audio_streams = [s for s in probe["streams"] if s["codec_type"] == "audio"]

            duration = float(probe["format"].get("duration", 0))
            if video_streams:
                w = video_streams[0].get("width", 0)
                h = video_streams[0].get("height", 0)
                resolution = f"{w}x{h}"
            else:
                resolution = "unknown"

            return {
                "duration": duration,
                "resolution": resolution,
                "has_audio": len(audio_streams) > 0,
            }
        except Exception as e:
            logger.warning(f"Could not probe video metadata: {e}")
            return {"duration": 0, "resolution": "unknown", "has_audio": False}
