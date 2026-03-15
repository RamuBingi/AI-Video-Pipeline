"""
ChromaDB vector store utilities.
Provides a consistent interface for storing and querying embeddings.
"""
import logging
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from config import config

logger = logging.getLogger(__name__)

_client: Optional[chromadb.PersistentClient] = None


def get_client() -> chromadb.PersistentClient:
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(
            path=config.chroma_persist_dir,
            settings=Settings(anonymized_telemetry=False),
        )
    return _client


def get_or_create_collection(pipeline_id: str) -> chromadb.Collection:
    """Get or create a ChromaDB collection scoped to the pipeline."""
    client = get_client()
    return client.get_or_create_collection(
        name=f"pipeline_{pipeline_id}",
        metadata={"hnsw:space": "cosine"},
    )


def document_exists(pipeline_id: str, source_url: str) -> bool:
    """Check if documents from the given source_url already exist."""
    collection = get_or_create_collection(pipeline_id)
    results = collection.get(where={"source_url": source_url}, limit=1)
    return len(results["ids"]) > 0


def add_documents(
    pipeline_id: str,
    texts: List[str],
    metadatas: List[Dict],
) -> List[str]:
    """
    Add documents to the ChromaDB collection.
    Generates embeddings via the OpenAI embedding model.
    Returns the list of document IDs.
    """
    from langchain_openai import OpenAIEmbeddings

    collection = get_or_create_collection(pipeline_id)

    embeddings_model = OpenAIEmbeddings(
        model=config.embedding_model,
        openai_api_key=config.openai_api_key,
    )
    embeddings = embeddings_model.embed_documents(texts)

    # Generate deterministic IDs based on source_url + chunk_index
    ids = []
    for meta in metadatas:
        source = meta.get("source_url", "")
        idx = meta.get("chunk_index", 0)
        doc_id = f"{pipeline_id}_{hash(source)}_{idx}"
        ids.append(doc_id)

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    logger.info(f"Upserted {len(ids)} documents into pipeline_{pipeline_id}")
    return ids


def query_documents(
    pipeline_id: str,
    query_text: str,
    k: int = 5,
) -> List[Dict]:
    """
    Query the vector store for similar documents.
    Returns a list of dicts with 'document', 'metadata', 'distance'.
    """
    from langchain_openai import OpenAIEmbeddings

    collection = get_or_create_collection(pipeline_id)

    embeddings_model = OpenAIEmbeddings(
        model=config.embedding_model,
        openai_api_key=config.openai_api_key,
    )
    query_embedding = embeddings_model.embed_query(query_text)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    output = []
    if results["ids"]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            output.append({"document": doc, "metadata": meta, "distance": dist})

    return output
