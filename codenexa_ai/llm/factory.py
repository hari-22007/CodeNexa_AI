
import os

from codenexa_ai.config import config
from codenexa_ai.observability.logger import get_logger

logger = get_logger(__name__)


def get_llm():
    """Return the configured chat model."""

    provider = config["llm"]["provider"]
    model = config["llm"]["model"]

    logger.info(f"Using LLM provider: {provider}, model: {model}")

    if provider == "groq":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1",
            use_responses_api=False,
            reasoning_effort="low",
            max_tokens=3000,
        )

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model)

    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=model)


def get_embedder():
    """Return the configured embedding model."""

    provider = config["embeddings"]["provider"]
    model = config["embeddings"]["model"]

    logger.info(f"Using embeddings provider: {provider}, model: {model}")

    if provider == "google":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model=model,
            output_dimensionality=config["embeddings"]["dims"],
        )

    if provider == "huggingface":
        from langchain_huggingface import HuggingFaceEmbeddings

        return HuggingFaceEmbeddings(model_name=model)

    from langchain_openai import OpenAIEmbeddings

    return OpenAIEmbeddings(model=model)
