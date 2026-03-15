import logging
from typing import List

from langchain.text_splitter import RecursiveCharacterTextSplitter
from vectorstore.chroma_store import get_or_create_collection, add_documents, document_exists

from agents.base_agent import BaseAgent, AgentError
from config import config

logger = logging.getLogger(__name__)

CHUNK_SIZE = 512
CHUNK_OVERLAP = 50


class EmbeddingAgent(BaseAgent):
    """
    Stage 3 — Store Embeddings.
    Chunks text and stores in ChromaDB scoped by pipeline ID.
    Skips documents already embedded (deduplication by source_url).
    """

    def run(self, input_data: dict) -> dict:
        text = input_data.get("extracted_text", "")
        pipeline_config = input_data.get("config", {})
        pipeline_id = pipeline_config.get("id", "default")
        source_url = input_data.get("scrape_url", "")

        if not text:
            raise AgentError("No extracted_text in context")

        # Deduplication: skip if URL already embedded
        if source_url and document_exists(pipeline_id, source_url):
            logger.info(f"URL already embedded, skipping: {source_url}")
            return {"embedding_ids": [], "chunks_count": 0, "skipped": True}

        # Chunk the text
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        chunks: List[str] = splitter.split_text(text)

        if not chunks:
            raise AgentError("No chunks generated from text")

        # Store in ChromaDB
        metadata = [
            {
                "source_url": source_url,
                "scraped_at": input_data.get("extracted_date", ""),
                "chunk_index": i,
                "title": input_data.get("extracted_title", ""),
                "pipeline_id": pipeline_id,
            }
            for i in range(len(chunks))
        ]

        ids = add_documents(pipeline_id, chunks, metadata)

        logger.info(f"Embedded {len(chunks)} chunks for pipeline {pipeline_id}")
        return {
            "embedding_ids": ids,
            "chunks_count": len(chunks),
            "embedding_model": config.embedding_model,
        }
