from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from prompts.validation import VALIDATION_PROMPT
from config import config


def build_validation_chain(llm_model: str = "gpt-4o"):
    """
    Build a LangChain LLM chain for video validation.

    Args:
        llm_model: The LLM model name to use.

    Returns:
        A LangChain LLMChain.
    """
    llm = ChatOpenAI(
        model=llm_model,
        temperature=0.0,  # Deterministic for QA
        openai_api_key=config.openai_api_key,
    )

    prompt = PromptTemplate(
        input_variables=[
            "script_json",
            "srt_content",
            "video_duration_seconds",
            "resolution",
            "has_audio",
        ],
        template=VALIDATION_PROMPT,
    )

    return LLMChain(llm=llm, prompt=prompt)
