"""
Lazy import of AI Layer agents to avoid circular import issues.
The AI layer agents are imported at task execution time.
"""
import importlib
import sys
import os


def get_stage_agents():
    """
    Returns a list of (stage_name, agent_instance) tuples.

    In production, the AI layer agents are available in the shared Python path.
    This file provides a clean separation between the backend task orchestration
    and the AI layer implementation.
    """
    # Add the ai-layer path to sys.path if running from within the backend container
    ai_layer_path = os.environ.get("AI_LAYER_PATH", "/ai_layer")
    if ai_layer_path not in sys.path:
        sys.path.insert(0, ai_layer_path)

    try:
        from agents.scraping_agent import ScrapingAgent
        from agents.extraction_agent import ExtractionAgent
        from agents.embedding_agent import EmbeddingAgent
        from agents.script_agent import ScriptAgent
        from agents.video_agent import VideoAgent
        from agents.audio_agent import AudioAgent
        from agents.sync_agent import SyncAgent
        from agents.video_agent import RenderAgent
        from agents.validation_agent import ValidationAgent
        from agents.publish_agent import PublishAgent
    except ImportError as e:
        raise RuntimeError(
            f"Could not import AI layer agents. Ensure the ai-layer is in the Python path: {e}"
        )

    # Agents are instantiated without config here; config is passed via context
    return [
        ("scrape", ScrapingAgent({})),
        ("extract", ExtractionAgent({})),
        ("embed", EmbeddingAgent({})),
        ("script", ScriptAgent({})),
        ("video", VideoAgent({})),
        ("audio", AudioAgent({})),
        ("sync", SyncAgent({})),
        ("render", RenderAgent({})),
        ("validate", ValidationAgent({})),
        ("publish", PublishAgent({})),
    ]
