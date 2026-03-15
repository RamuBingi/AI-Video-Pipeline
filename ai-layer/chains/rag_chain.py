import os
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from config import config


def build_rag_chain(pipeline_id: str, llm_model: str = "gpt-4o"):
    """
    Build a LangChain RAG chain backed by ChromaDB.

    Args:
        pipeline_id: Used to scope the ChromaDB collection.
        llm_model: The LLM model name to use for generation.

    Returns:
        A LangChain RetrievalQA chain.
    """
    embeddings = OpenAIEmbeddings(
        model=config.embedding_model,
        openai_api_key=config.openai_api_key,
    )

    vectorstore = Chroma(
        collection_name=f"pipeline_{pipeline_id}",
        embedding_function=embeddings,
        persist_directory=config.chroma_persist_dir,
    )

    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5},
    )

    llm = ChatOpenAI(
        model=llm_model,
        temperature=0.7,
        openai_api_key=config.openai_api_key,
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
    )

    return chain
