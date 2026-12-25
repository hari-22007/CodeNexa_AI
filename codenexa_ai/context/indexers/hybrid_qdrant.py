
from pathlib import Path
from functools import lru_cache

from langchain_qdrant import (
    QdrantVectorStore,
    RetrievalMode,
    FastEmbedSparse,
)
from langchain_core.documents import Document
from qdrant_client import QdrantClient

from codenexa_ai.config import config
from codenexa_ai.context.indexers.code_parser import (
    parse_file,
    get_source_files,
)
from codenexa_ai.llm.factory import get_embedder
from codenexa_ai.observability.logger import get_logger


logger = get_logger(__name__)


RETRIEVAL_MODE_MAP = {
    "dense": RetrievalMode.DENSE,
    "sparse": RetrievalMode.SPARSE,
    "hybrid": RetrievalMode.HYBRID,
}


def _get_retrieval_mode() -> RetrievalMode:
    mode = config["vector_store"].get("retrieval_mode", "hybrid")
    return RETRIEVAL_MODE_MAP.get(mode, RetrievalMode.HYBRID)


def _local_path():
    path = Path(__file__).resolve().parents[3] / ".codenexa" / "qdrant_local"
    path.mkdir(parents=True, exist_ok=True)
    return str(path)


@lru_cache(maxsize=1)
def get_local_store():
    return QdrantVectorStore.from_existing_collection(
        embedding=get_embedder(),
        sparse_embedding=FastEmbedSparse(model_name="Qdrant/bm25"),
        retrieval_mode=_get_retrieval_mode(),
        path=_local_path(),
        collection_name=config["qdrant"]["collection_name"],
    )


def index_codebase(repo_path: str) -> QdrantVectorStore:
    """
    Parse all source files, embed with dense + sparse vectors
    and store in Qdrant.

    Supports dense, sparse, and hybrid retrieval modes.
    Skips indexing if collection already has data.
    """

    embedder = get_embedder()
    collection_name = config["qdrant"]["collection_name"]

    retrieval_mode = _get_retrieval_mode()
    # Reuse one client per process: embedded Qdrant locks its directory.
    if get_local_store.cache_info().currsize:
        return get_local_store()
    client = QdrantClient(path=_local_path())
    try:
        exists = client.collection_exists(collection_name)
        has_points = exists and client.get_collection(collection_name).points_count > 0
    finally:
        client.close()
    if has_points:
        return get_local_store()

    logger.info(f"Starting hybrid indexing of {repo_path}")

    files = get_source_files(repo_path)
    docs = []

    for filepath in files:
        try:
            chunks = parse_file(filepath)
        except (SyntaxError, ValueError) as e:
            logger.error(f"Skipping {filepath}: {e}")
            continue

        for chunk in chunks:
            docs.append(
                Document(
                    page_content=chunk.content,
                    metadata={
                        "source": chunk.source,
                        "name": chunk.name,
                        "type": chunk.type,
                        "start_line": chunk.start_line,
                        "end_line": chunk.end_line,
                    },
                )
            )

            logger.debug(
                f"  Indexed {chunk.type} '{chunk.name}' from {filepath}"
            )

    if not docs:
        raise ValueError("No indexable documents found.")
    vector_store = QdrantVectorStore.from_documents(
        docs,
        embedder,
        sparse_embedding=FastEmbedSparse(
            model_name="Qdrant/bm25"
        ),
        retrieval_mode=retrieval_mode,
        path=_local_path(),
        collection_name=collection_name,
        batch_size=50,
    )

    logger.info(
        f"Hybrid indexing complete. Total chunks: {len(docs)}"
    )

    vector_store.client.close()
    return get_local_store()


def show_index(vector_store: QdrantVectorStore) -> None:
    """Display all documents stored in the Qdrant collection."""

    from rich.console import Console

    console = Console()
    client = vector_store.client

    collection_name = config["qdrant"]["collection_name"]

    results = client.scroll(
        collection_name=collection_name,
        with_payload=True,
        with_vectors=False,
        limit=1000,
    )

    points = results[0]

    console.print(
        f"\n[bold]Hybrid Index — {len(points)} chunks[/bold]\n"
    )

    for i, point in enumerate(points):
        content = point.payload.get("page_content", "")
        meta = point.payload.get("metadata", {})

        console.print(
            f"[bold cyan]── Chunk {i+1} "
            f"──────────────────────────[/bold cyan]"
        )

        console.print(
            f"  File     : {meta.get('source', 'unknown')}"
        )

        console.print(
            f"  Name     : {meta.get('name', 'unknown')} "
            f"({meta.get('type', 'unknown')})"
        )

        console.print(
            f"  Lines    : {meta.get('start_line')} - "
            f"{meta.get('end_line')}"
        )

        console.print(
            f"  Code     :\n[dim]{content[:300]}[/dim]\n"
        )
