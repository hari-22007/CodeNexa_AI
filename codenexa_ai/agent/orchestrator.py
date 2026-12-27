from codenexa_ai.observability.logger import get_logger
from codenexa_ai.agent.tools import search_codebase
from codenexa_ai.llm.factory import get_llm

logger = get_logger(__name__)


async def handle_query(agent, question: str, thread_id: str) -> str:
    """Invoke the full agent with persistent memory."""

    logger.info(f"Handling query for session {thread_id}: {question}")

    agent_config = {"configurable": {"thread_id": thread_id}}

    try:
        response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]},
            agent_config,
        )

        return response["messages"][-1].content

    except Exception as e:
        logger.error(f"Agent error: {e}")
        return f"Error: {e}"


async def handle_ask_query(question: str) -> str:
    """Search once and generate an answer from the retrieved code."""

    try:
        logger.info("Starting single-search query")

        context = await search_codebase.ainvoke(
            {"query": question}
        )

        llm = get_llm()

        response = await llm.ainvoke([
            {
                "role": "system",
                "content": (
                    "You are a senior software engineer. "
                   "Answer using only the supplied code excerpts. "
                    "Keep your answer under 250 words. "
                    "Use short bullet points, not ASCII diagrams or tables. "
                    "Mention relevant files and line numbers when available. "
                    "Do not invent components or architecture details. "
                    "If context is insufficient, state what is missing."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question:\n{question}\n\n"
                    f"Retrieved code:\n{context}"
                ),
            },
        ])

        logger.info(f"Token usage: {response.usage_metadata}")
        logger.info(f"Response metadata: {response.response_metadata}")

        return response.content

    except Exception as e:
        logger.error(f"Ask query error: {e}")
        return f"Error: {e}"
