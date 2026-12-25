from codenexa_ai.context.indexers.hybrid_qdrant import get_local_store


def retrieve(query: str, k: int = 5) -> list[dict]:
    store = get_local_store()
    results = store.similarity_search_with_score(query, k=k)
    chunks = []
    for doc, score in results:
        meta = doc.metadata
        chunks.append({
            "content": doc.page_content,
            "source": meta.get("source", "unknown"),
            "name": meta.get("name", "unknown"),
            "type": meta.get("type", "unknown"),
            "start_line": meta.get("start_line"),
            "end_line": meta.get("end_line"),
            "score": score,
        })
    return chunks
