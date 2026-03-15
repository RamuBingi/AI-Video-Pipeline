import json
import logging

from chains.rag_chain import build_rag_chain
from prompts.script_generation import SCRIPT_GENERATION_PROMPT
from agents.base_agent import BaseAgent, AgentError
from config import config

logger = logging.getLogger(__name__)


class ScriptAgent(BaseAgent):
    """
    Stage 4 — Generate Script via RAG.
    Queries the vector store and generates a structured script JSON.
    """

    def run(self, input_data: dict) -> dict:
        pipeline_config = input_data.get("config", {})
        pipeline_id = pipeline_config.get("id", "default")
        language = pipeline_config.get("language", "en")
        title = input_data.get("extracted_title", "")
        duration_target = 45  # Seconds — midpoint of 30–60s range

        chain = build_rag_chain(pipeline_id, config.llm_model)

        prompt = SCRIPT_GENERATION_PROMPT.format(
            retrieved_context="{context}",  # Filled by RAG chain
            duration_target=duration_target,
            language=language,
        )

        query = f"Write a short-form video script about: {title}"
        result = chain.invoke({"query": query})
        raw_output = result.get("result", "")

        try:
            script = json.loads(raw_output)
        except json.JSONDecodeError:
            # Attempt to extract JSON from the response
            import re
            json_match = re.search(r"\{.*\}", raw_output, re.DOTALL)
            if json_match:
                script = json.loads(json_match.group())
            else:
                raise AgentError(f"LLM returned non-JSON output: {raw_output[:200]}")

        if "scenes" not in script or not script["scenes"]:
            raise AgentError("Script missing 'scenes' array")

        logger.info(f"Generated script: {script.get('title', '')} ({script.get('total_duration_seconds', 0)}s)")
        return {"script": script}
