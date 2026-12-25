
from codenexa_ai.config import config
from codenexa_ai.observability.logger import get_logger


logger = get_logger(__name__)


def get_retriever():
    """Return the right retrieve function based on RAG mode and vector store."""

    mode = config["rag"]["mode"]
    provider = config["vector_store"]["provider"]

    if mode == "hybrid" and provider == "qdrant":
        from .hybrid_qdrant import retrieve
    elif provider == "qdrant":
        from .semantic_qdrant import retrieve
    else:
        from .semantic_chroma import retrieve

    return retrieve
