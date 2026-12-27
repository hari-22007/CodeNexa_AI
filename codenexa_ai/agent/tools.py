from langchain.tools import tool

from codenexa_ai.context.retrievers.factory import get_retriever
from codenexa_ai.observability.logger import get_logger

logger = get_logger(__name__)


@tool
def search_codebase(query: str) -> str:
    """Search existing code. Not needed for creating new files."""
    try:
        chunks = get_retriever()(query, k=3)
    except Exception as e:
        logger.warning(f"Search unavailable: {e}")
        return "No indexed code in this folder. Continue with the other tools."

    if not chunks:
        return "No relevant code found."

    return "\n---\n".join(
        f"File: {c['source']} (lines {c['start_line']}-{c['end_line']})\n"
        f"{c['content'][:1200]}"
        for c in chunks
    )