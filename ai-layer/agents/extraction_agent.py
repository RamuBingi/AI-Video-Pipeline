import logging
import trafilatura

from agents.base_agent import BaseAgent, AgentError

logger = logging.getLogger(__name__)


class ExtractionAgent(BaseAgent):
    """
    Stage 2 — Extract Relevant Text.
    Uses trafilatura to strip boilerplate and extract main content.
    """

    def run(self, input_data: dict) -> dict:
        raw_html = input_data.get("raw_html", "")
        if not raw_html:
            raise AgentError("No raw_html in context")

        extracted = trafilatura.extract(
            raw_html,
            include_comments=False,
            include_tables=True,
            no_fallback=False,
            output_format="json",
        )

        if not extracted:
            raise AgentError("Failed to extract meaningful content from HTML")

        import json
        data = json.loads(extracted)

        title = data.get("title", "")
        body = data.get("text", "")
        date = data.get("date", "")

        if len(body) < 100:
            raise AgentError(f"Extracted content too short ({len(body)} chars)")

        logger.info(f"Extracted {len(body)} chars, title='{title[:60]}'")

        return {
            "extracted_text": body,
            "extracted_title": title,
            "extracted_date": date,
            "extracted_char_count": len(body),
        }
