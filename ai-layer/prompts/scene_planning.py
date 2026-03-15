SCENE_PLANNING_PROMPT = """
You are a video director planning visuals for a faceless short-form video.

SCRIPT:
{script_json}

For each scene, provide a detailed visual plan:

1. Background type: stock footage keyword, solid color + motion graphic, or AI-generated image.
2. Text overlay: position (top/center/bottom), font style (bold/regular), animation (fade-in/slide-up).
3. Transition: cut, fade, slide, zoom.
4. Pacing notes: any speed ramp, slow motion, or emphasis beats.

OUTPUT FORMAT (strict JSON, no markdown fences):
{{
  "scenes": [
    {{
      "scene_number": 1,
      "background": {{"type": "stock_footage", "query": "city skyline timelapse"}},
      "text_overlay": {{"text": "string", "position": "bottom", "style": "bold", "animation": "fade-in"}},
      "transition_in": "fade",
      "pacing_notes": "Quick cuts, high energy"
    }}
  ]
}}
"""
