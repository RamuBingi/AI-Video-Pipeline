SCRIPT_GENERATION_PROMPT = """
You are a professional short-form video scriptwriter.

CONTEXT FROM SOURCE MATERIAL:
{retrieved_context}

TASK:
Write a script for a {duration_target}-second short-form video about the topic above.
Language: {language}

REQUIREMENTS:
- The video is faceless (no human presenter). Visuals are stock footage, graphics, and text overlays.
- Break the script into 4–6 scenes.
- Each scene should be 5–12 seconds.
- Write compelling narration text optimized for text-to-speech.
- Write a visual description for each scene (what the viewer sees).
- Write subtitle text for each scene (concise, max 15 words per line).
- Total duration must be between 30 and 60 seconds.
- Tone: informative, engaging, slightly dramatic. Hook the viewer in the first 3 seconds.

OUTPUT FORMAT (strict JSON, no markdown fences):
{{
  "title": "string",
  "scenes": [
    {{
      "scene_number": 1,
      "duration_seconds": 8,
      "narration": "string (spoken text)",
      "visual_description": "string (what viewer sees)",
      "subtitle_text": "string (on-screen text)"
    }}
  ],
  "total_duration_seconds": 45,
  "language": "{language}"
}}
"""
