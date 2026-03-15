"""
Pinecone vector store utilities — optional alternative to ChromaDB for production scale.

To enable:
1. Install pinecone-client: pip install pinecone-client
2. Set PINECONE_API_KEY and PINECONE_INDEX_NAME environment variables.
3. Update EmbeddingAgent to use pinecone_store instead of chroma_store.
"""
import logging
import os
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY", "")
PINECONE_INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "ai-video-pipeline")
PINECONE_DIMENSION = 1536  # OpenAI text-embedding-3-small


def get_index():
    """Get or create a Pinecone index."""
    try:
        from pinecone import Pinecone, ServerlessSpec
    except ImportError:
        raise ImportError("pinecone-client not installed. Run: pip install pinecone-client")

    pc = Pinecone(api_key=PINECONE_API_KEY)

    if PINECONE_INDEX_NAME not in pc.list_indexes().names():
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=PINECONE_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )

    return pc.Index(PINECONE_INDEX_NAME)


def document_exists(pipeline_id: str, source_url: str) -> bool:
    """Check if documents from the given source_url already exist in Pinecone."""
    index = get_index()
    results = index.query(
        vector=[0.0] * PINECONE_DIMENSION,
        filter={"pipeline_id": pipeline_id, "source_url": source_url},
        top_k=1,
        include_metadata=False,
    )
    return len(results["matches"]) > 0


def add_documents(
    pipeline_id: str,
    texts: List[str],
    metadatas: List[Dict],
) -> List[str]:
    """Add documents to Pinecone."""
    from langchain_openai import OpenAIEmbeddings
    from config import config

    index = get_index()
    embeddings_model = OpenAIEmbeddings(model=config.embedding_model, openai_api_key=config.openai_api_key)
    embeddings = embeddings_model.embed_documents(texts)

    ids = []
    vectors = []
    for i, (text, meta, emb) in enumerate(zip(texts, metadatas, embeddings)):
        doc_id = f"{pipeline_id}_{hash(meta.get('source_url', ''))}_{meta.get('chunk_index', i)}"
        ids.append(doc_id)
        vectors.append({
            "id": doc_id,
            "values": emb,
            "metadata": {**meta, "text": text, "pipeline_id": pipeline_id},
        })

    index.upsert(vectors=vectors, namespace=pipeline_id)
    logger.info(f"Upserted {len(ids)} documents into Pinecone (namespace={pipeline_id})")
    return ids
