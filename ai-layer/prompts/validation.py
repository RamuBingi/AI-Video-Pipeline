VALIDATION_PROMPT = """
You are a QA reviewer for short-form social media videos.

SCRIPT:
{script_json}

SUBTITLE FILE (SRT):
{srt_content}

VIDEO METADATA:
- Duration: {video_duration_seconds} seconds
- Resolution: {resolution}
- Audio track present: {has_audio}

VALIDATION CHECKLIST:
1. SUBTITLE-SCRIPT MATCH: Do subtitles accurately reflect the narration in the script? Flag any missing or mismatched lines.
2. TIMING: Does the total subtitle duration align with the video duration (within 2 seconds)?
3. DURATION COMPLIANCE: Is the video between 30 and 60 seconds?
4. COMPLETENESS: Are all scenes from the script represented in the subtitles and video?
5. FORMAT: Is the resolution vertical (width < height)? Is audio present?

OUTPUT FORMAT (strict JSON, no markdown fences):
{{
  "passed": true | false,
  "checks": [
    {{
      "check": "subtitle_script_match",
      "passed": true | false,
      "details": "string"
    }},
    {{
      "check": "timing_alignment",
      "passed": true | false,
      "details": "string"
    }},
    {{
      "check": "duration_compliance",
      "passed": true | false,
      "details": "string"
    }},
    {{
      "check": "completeness",
      "passed": true | false,
      "details": "string"
    }},
    {{
      "check": "format",
      "passed": true | false,
      "details": "string"
    }}
  ],
  "failed_stage_suggestion": "string or null (e.g., 'audio', 'video', 'sync')"
}}
"""
