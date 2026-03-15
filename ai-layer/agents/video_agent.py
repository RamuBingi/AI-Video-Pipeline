import logging
import os
import tempfile

from agents.base_agent import BaseAgent, AgentError
from tools.video_tools import generate_scene_ffmpeg, generate_scene_api

logger = logging.getLogger(__name__)


class VideoAgent(BaseAgent):
    """
    Stage 5 — Generate Video Scenes.
    Dispatches to the configured video generation tool.
    """

    def run(self, input_data: dict) -> dict:
        script = input_data.get("script", {})
        pipeline_config = input_data.get("config", {})
        video_tool = pipeline_config.get("video_tool", "ffmpeg_stock")

        scenes = script.get("scenes", [])
        if not scenes:
            raise AgentError("Script has no scenes")

        scene_video_paths = []
        work_dir = tempfile.mkdtemp(prefix="video_pipeline_")

        for scene in scenes:
            scene_num = scene["scene_number"]
            visual_description = scene["visual_description"]
            duration = scene["duration_seconds"]

            output_path = os.path.join(work_dir, f"scene_{scene_num:02d}.mp4")

            if video_tool == "ffmpeg_stock":
                generate_scene_ffmpeg(visual_description, duration, output_path)
            else:
                generate_scene_api(video_tool, visual_description, duration, output_path)

            scene_video_paths.append(output_path)
            logger.info(f"Generated scene {scene_num} video: {output_path}")

        return {
            "scene_video_paths": scene_video_paths,
            "work_dir": work_dir,
            "video_tool_used": video_tool,
        }


class RenderAgent(BaseAgent):
    """
    Stage 8 — Render Final Video.
    Concatenates scene videos, overlays subtitles, mixes audio.
    Uploads the final MP4 to object storage.
    """

    def run(self, input_data: dict) -> dict:
        import uuid
        from tools.video_tools import render_final_video
        from config import config
        import boto3
        from botocore.client import Config as BotoConfig

        scene_video_paths = input_data.get("scene_video_paths", [])
        audio_paths = input_data.get("audio_paths", [])
        srt_path = input_data.get("srt_path", "")
        work_dir = input_data.get("work_dir", tempfile.mkdtemp())

        if not scene_video_paths:
            raise AgentError("No scene video paths in context")

        output_path = os.path.join(work_dir, "final_video.mp4")
        render_final_video(scene_video_paths, audio_paths, srt_path, output_path)

        # Upload to S3/MinIO
        key = f"videos/{uuid.uuid4()}/final.mp4"
        s3 = boto3.client(
            "s3",
            endpoint_url=config.s3_endpoint,
            aws_access_key_id=config.s3_access_key,
            aws_secret_access_key=config.s3_secret_key,
            config=BotoConfig(signature_version="s3v4"),
        )
        try:
            s3.head_bucket(Bucket=config.s3_bucket)
        except Exception:
            s3.create_bucket(Bucket=config.s3_bucket)

        s3.upload_file(output_path, config.s3_bucket, key)
        video_url = f"{config.s3_endpoint}/{config.s3_bucket}/{key}"

        logger.info(f"Rendered final video: {video_url}")
        return {"final_video_url": video_url, "final_video_path": output_path}
