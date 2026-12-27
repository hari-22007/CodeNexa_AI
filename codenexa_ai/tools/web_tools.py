from ddgs import DDGS
from langchain.tools import tool


@tool
def web_search(query: str) -> str:
    """Search the web for current information."""
    try:
        results = DDGS().text(query, max_results=4)
        return "\n\n".join(
            f"{r['title']}\n{r['href']}\n{r['body'][:300]}" for r in results
        ) or "No results."
    except Exception as e:
        return f"Search failed: {e}"
