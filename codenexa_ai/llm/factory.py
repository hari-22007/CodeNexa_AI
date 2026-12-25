
from codenexa_ai.config import config
from codenexa_ai.observability.logger import get_logger

logger = get_logger(__name__)


def get_llm():
    """Return the configured LangChain chat model."""

    provider = config["llm"]["provider"]
    model = config["llm"]["model"]

    logger.info(f"Using LLM provider: {provider}, model: {model}")

    if provider == "ollama":
        from langchain_ollama import ChatOllama

        base_url = config["llm"].get(
            "base_url",
            "http://localhost:11434"
        )

        return ChatOllama(
            model=model,
            base_url=base_url,
            temperature=0
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model)

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model)

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")


def get_embedder():
    """Return the configured embedding model."""

    provider = config["embeddings"]["provider"]
    model = config["embeddings"]["model"]

    logger.info(f"Using embeddings provider: {provider}, model: {model}")

    if provider == "ollama":
        from langchain_ollama import OllamaEmbeddings

        base_url = config["embeddings"].get(
            "base_url",
            "http://localhost:11434"
        )

        return OllamaEmbeddings(
            model=model,
            base_url=base_url
        )

    elif provider == "huggingface":
        from langchain_huggingface import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(model_name=model)

    elif provider == "openai":
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(model=model)

    else:
        raise ValueError(f"Unsupported embedding provider: {provider}")
