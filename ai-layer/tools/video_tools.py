"""
Video generation and rendering utilities.
Wraps FFmpeg for local rendering and API clients for cloud-based generation.
"""
import logging
import os
import subprocess
import tempfile
from typing import List

logger = logging.getLogger(__name__)

# Default stock footage directory — mount a volume with royalty-free clips
STOCK_FOOTAGE_DIR = os.environ.get("STOCK_FOOTAGE_DIR", "./stock_footage")

# Target format: vertical 1080x1920 (9:16)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920


def generate_scene_ffmpeg(
    visual_description: str,
    duration_seconds: float,
    output_path: str,
) -> None:
    """
    Generate a scene video using FFmpeg with stock footage.
    Falls back to a black background with text overlay if no stock footage matches.
    """
    # Select a stock clip based on keywords in the visual description
    clip_path = _find_stock_clip(visual_description)

    if clip_path:
        _trim_and_resize(clip_path, duration_seconds, output_path)
    else:
        # Fallback: generate a solid-color background with text
        _generate_text_scene(visual_description, duration_seconds, output_path)


def _find_stock_clip(query: str) -> str | None:
    """Find the most relevant stock footage clip for the given query."""
    if not os.path.isdir(STOCK_FOOTAGE_DIR):
        return None

    query_words = set(query.lower().split())
    best_match = None
    best_score = 0

    for filename in os.listdir(STOCK_FOOTAGE_DIR):
        if not filename.endswith((".mp4", ".mov")):
            continue
        file_words = set(filename.lower().replace("_", " ").replace("-", " ").split(".")[0].split())
        score = len(query_words & file_words)
        if score > best_score:
            best_score = score
            best_match = os.path.join(STOCK_FOOTAGE_DIR, filename)

    return best_match


def _trim_and_resize(input_path: str, duration: float, output_path: str) -> None:
    """Trim and resize a video clip to the target dimensions and duration."""
    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-t", str(duration),
        "-vf", f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=increase,"
               f"crop={VIDEO_WIDTH}:{VIDEO_HEIGHT},setsar=1",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-an",  # Remove audio (added separately)
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def _generate_text_scene(text: str, duration: float, output_path: str) -> None:
    """Generate a black background with centered text overlay."""
    safe_text = text[:80].replace(":", "\\:").replace("'", "\\'")
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"color=black:size={VIDEO_WIDTH}x{VIDEO_HEIGHT}:duration={duration}:rate=30",
        "-vf", (
            f"drawtext=text='{safe_text}':fontsize=48:fontcolor=white:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:line_spacing=10"
        ),
        "-c:v", "libx264",
        "-preset", "fast",
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def generate_scene_api(
    tool: str,
    visual_description: str,
    duration_seconds: float,
    output_path: str,
) -> None:
    """Generate a scene video using an external API (Runway, Pika, D-ID)."""
    if tool == "runway":
        _generate_runway(visual_description, duration_seconds, output_path)
    elif tool == "pika":
        _generate_pika(visual_description, duration_seconds, output_path)
    elif tool == "did":
        _generate_did(visual_description, duration_seconds, output_path)
    else:
        raise ValueError(f"Unknown video API tool: {tool}")


def _generate_runway(description: str, duration: float, output_path: str) -> None:
    """Placeholder for Runway ML API integration."""
    raise NotImplementedError("Runway API integration not yet implemented. Add your API client here.")


def _generate_pika(description: str, duration: float, output_path: str) -> None:
    """Placeholder for Pika Labs API integration."""
    raise NotImplementedError("Pika API integration not yet implemented. Add your API client here.")


def _generate_did(description: str, duration: float, output_path: str) -> None:
    """Placeholder for D-ID API integration."""
    raise NotImplementedError("D-ID API integration not yet implemented. Add your API client here.")


def render_final_video(
    scene_paths: List[str],
    audio_paths: List[str],
    srt_path: str,
    output_path: str,
) -> None:
    """
    Render the final video by concatenating scenes, mixing audio, and burning in subtitles.
    """
    if not scene_paths:
        raise ValueError("No scene video paths provided")

    work_dir = os.path.dirname(output_path)

    # Step 1: Concatenate scene videos
    concat_path = os.path.join(work_dir, "concat.mp4")
    _concatenate_videos(scene_paths, concat_path)

    # Step 2: Create a merged audio track
    if audio_paths:
        merged_audio = os.path.join(work_dir, "merged_audio.mp3")
        _merge_audio(audio_paths, merged_audio)
    else:
        merged_audio = None

    # Step 3: Combine video + audio + subtitles
    _combine_video_audio_subs(concat_path, merged_audio, srt_path, output_path)
    logger.info(f"Final video rendered: {output_path}")


def _concatenate_videos(video_paths: List[str], output_path: str) -> None:
    """Concatenate multiple video files using FFmpeg concat demuxer."""
    work_dir = os.path.dirname(output_path)
    list_file = os.path.join(work_dir, "concat_list.txt")

    with open(list_file, "w") as f:
        for path in video_paths:
            f.write(f"file '{path}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def _merge_audio(audio_paths: List[str], output_path: str) -> None:
    """Concatenate multiple audio files."""
    work_dir = os.path.dirname(output_path)
    list_file = os.path.join(work_dir, "audio_list.txt")

    with open(list_file, "w") as f:
        for path in audio_paths:
            f.write(f"file '{path}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-c", "copy",
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def _combine_video_audio_subs(
    video_path: str,
    audio_path: str | None,
    srt_path: str,
    output_path: str,
) -> None:
    """Combine video with audio and burned-in subtitles."""
    vf_filters = []

    if srt_path and os.path.exists(srt_path):
        safe_srt = srt_path.replace(":", "\\:")
        vf_filters.append(
            f"subtitles={safe_srt}:force_style='FontName=Arial,FontSize=32,"
            f"PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=2,"
            f"Alignment=2,MarginV=40'"
        )

    vf_str = ",".join(vf_filters) if vf_filters else "null"

    if audio_path and os.path.exists(audio_path):
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-i", audio_path,
            "-vf", vf_str,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            output_path,
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-i", video_path,
            "-vf", vf_str,
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-an",
            output_path,
        ]

    subprocess.run(cmd, check=True, capture_output=True)
