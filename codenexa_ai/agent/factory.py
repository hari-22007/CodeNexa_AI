from langchain.agents import create_agent

from codenexa_ai.tools.web_tools import web_search

from codenexa_ai.llm.factory import get_llm
from codenexa_ai.agent.tools import search_codebase
from codenexa_ai.observability.logger import get_logger
from codenexa_ai.tools.terminal_tools import run_command, run_in_directory
from codenexa_ai.tools.filesystem_tools import (
    read_file,
    write_file,
    append_file,
    list_directory,
    file_exists,
)
from codenexa_ai.mcp.codenexa_mcp_client import get_codenexa_mcp_tools
from codenexa_ai.skills.skill_tools import load_skill, build_skills_prompt
from codenexa_ai.tools.web_tools import web_search
from codenexa_ai.memory.short_term import get_summarization_middleware

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are a senior software engineer working in the user's current folder.
For questions about the existing code, use search_codebase first and cite file names, function names and line numbers. If you cannot find the answer, say so.
For new files or code, use write_file with relative paths.
For current or external information, use web_search."""


async def build_agent(checkpointer, mcp_servers=()):
    """Create the full agent with persistent memory."""

    llm = get_llm()
    mcp_tools = await get_codenexa_mcp_tools(
    server_names=mcp_servers
    )

    # Limit GitHub tools exposed to the LLM.
    if mcp_servers and set(mcp_servers) == {"github"}:
        github_allowed = {
            "search_repositories",
            "search_code",
            "get_file_contents",
        }
        mcp_tools = [
            tool for tool in mcp_tools
            if tool.name in github_allowed
        ]
        logger.info(
            f"GitHub tools exposed: {[t.name for t in mcp_tools]}"
        )

    skills_prompt = build_skills_prompt()
    full_prompt = SYSTEM_PROMPT

    if skills_prompt:
        full_prompt = SYSTEM_PROMPT + "\n\n" + skills_prompt

    tools = [
        search_codebase,
        web_search,
        load_skill,
        run_command,
        run_in_directory,
        read_file,
        write_file,
        append_file,
        list_directory,
        file_exists,
        *mcp_tools,
    ]
    logger.info(f"Agent tools: {[t.name for t in tools]}")
    logger.info(f"MCP tools loaded: {len(mcp_tools)}")
    logger.info(f"System prompt characters: {len(full_prompt)}")
    return create_agent(
        llm,
        tools=tools,
        system_prompt=full_prompt,
        checkpointer=checkpointer,
    )


async def build_ask_agent(checkpointer):
    """Create a lightweight agent for code questions."""

    llm = get_llm()

    return create_agent(
        llm,
        tools=[search_codebase],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )

SYSTEM_PROMPT += "\nWhen creating new files, call write_file directly without searching first. Keep replies short."

SYSTEM_PROMPT += "\nWhen creating new files, call write_file directly without searching first. Keep replies short."
import os
def _confirm(t, needs_ok):
    """Confirm an operation based on a prompt and a yes/no answer.

    Parameters
    ----------
    t : str
        Prompt text to display to the user.
    needs_ok : bool, optional
        If True, the user must type "ok" (case‑insensitive) to proceed.

    Returns
    -------
    bool
        ``True`` if the user confirmed, ``False`` otherwise.
    """
    print(t)
    if needs_ok:
        reply = input("Type 'ok' to confirm: ")
        return reply.strip().lower() == "ok"
    else:
        reply = input("Proceed? (y/n): ")
        return reply.strip().lower() in ("y", "yes")

    original = t.func
    def guarded(*args, **kwargs):
        return original(*args, **kwargs)

    details = kwargs or args
    if needs_ok(details) and input(f"\nAllow {t.name}: {str(details)[:200]} ? (y/n) ").strip().lower() != "y":
        return None
        return "The user refused this action. Do not retry it."
    return original(*args, **kwargs)
    t.func = guarded
