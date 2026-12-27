import hashlib
from codenexa_ai.context.indexers.code_parser import get_source_files
import asyncio
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.prompt import Prompt

from codenexa_ai.config import config
from codenexa_ai.context.indexers.factory import (
    get_indexer,
    get_index_inspector,
)
from codenexa_ai.llm.factory import get_llm, get_embedder
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from codenexa_ai.agent.factory import build_agent
from codenexa_ai.memory.short_term import get_checkpointer_db_path
from codenexa_ai.agent.orchestrator import (
    handle_query,
    handle_ask_query,
)
from codenexa_ai.memory.session import (
    get_current_session,
    new_session,
    switch_session,
)
from codenexa_ai.observability.logger import get_logger
from codenexa_ai.tasks.orchestrator import handle_plan_command
from codenexa_ai.tasks.status import show_task_status

load_dotenv(Path(__file__).parent.parent / ".env")

console = Console()
logger = get_logger(__name__)


def get_or_create_index():
    repo = str(Path.cwd())
    config["qdrant"]["collection_name"] = "codenexa_" + hashlib.md5(repo.encode()).hexdigest()[:10]
    if not get_source_files(repo):
        return None
    return get_indexer()(repo)


async def initialize(checkpointer):
    """Initialize the project components."""

    llm = get_llm()
    embedder = get_embedder()

    console.print(
        f"[dim]LLM: {config['llm']['provider']} / "
        f"{config['llm']['model']}[/dim]"
    )

    console.print(
        f"[dim]Embedder: {config['embeddings']['provider']} / "
        f"{config['embeddings']['model']}[/dim]"
    )

    index = get_or_create_index()
    

    session_id = get_current_session()

    console.print(f"[dim]Session: {session_id}[/dim]")
    console.print("[green]✓ Ready[/green]\n")

    return llm, embedder, index, session_id


async def _run_async():
    logger.info("Starting CodeNexa")

    console.print(
        "\n[bold blue]CodeNexa Claude[/bold blue] "
        "— RAG-powered code assistant"
    )

    async with AsyncSqliteSaver.from_conn_string(
        get_checkpointer_db_path()
    ) as checkpointer:

        llm, embedder, index, session_id = (
            await initialize(checkpointer)
        )

        agents = {}

        console.print("Type [bold]'/exit'[/bold] to quit\n")

        while True:
            user_input = Prompt.ask(
                "[bold green]>[/bold green]"
            ).strip()

            if not user_input:
                continue

            if not user_input.startswith("/"):
                user_input = "/agent " + user_input

            if user_input.lower() in ("/exit", "/quit"):
                logger.info("Shutting down")
                console.print("[dim]Goodbye![/dim]")
                break

            elif user_input.startswith((
                "/agent ",
                "/agent_github ",
                "/agent_filesystem ",
                "/agent_all ",
            )):
                command, question = user_input.split(" ", 1)
                question = question.strip()

                server_map = {
                    "/agent": (),
                    "/agent_github": ("github",),
                    "/agent_filesystem": ("filesystem",),
                    "/agent_all": ("github", "filesystem"),
                }

                servers = server_map[command]

                if servers not in agents:
                    agents[servers] = await build_agent(
                        checkpointer,
                        mcp_servers=servers,
                    )

                agent = agents[servers]

                logger.info(f"Agent command received: {question}")
                console.print("[dim]Agent working...[/dim]")

                response = await handle_query(
                    agent, question, session_id
                )

                console.print(response, markup=False)

            elif user_input.startswith("/ask "):
                question = user_input.removeprefix("/ask ").strip()

                logger.info(f"Ask command received: {question}")
                console.print("[dim]Searching codebase...[/dim]")

                response = await handle_ask_query(question)
                console.print(response, markup=False)

            elif user_input.startswith("/chat "):
                question = user_input.removeprefix("/chat ").strip()

                response = await llm.ainvoke([
                    {
                        "role": "system",
                        "content": "You are a helpful AI assistant."
                    },
                    {
                        "role": "user",
                        "content": question
                    }
                ])

                console.print(response.content, markup=False)

            elif user_input == "/new_session":
                session_id = new_session()
                console.print(
                    f"[green]New session started: {session_id}[/green]"
                )

            elif user_input.startswith("/switch "):
                target = user_input.removeprefix("/switch ").strip()
                session_id = switch_session(target)

                console.print(
                    f"[green]Switched to session: {session_id}[/green]"
                )

            elif user_input == "/session":
                console.print(
                    f"[dim]Current session: {session_id}[/dim]"
                )
            
            elif user_input == "/reindex":
                import os
                from qdrant_client import QdrantClient
                config["qdrant"]["collection_name"] = "codenexa_" + hashlib.md5(str(Path.cwd()).encode()).hexdigest()[:10]
                QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY")).delete_collection(config["qdrant"]["collection_name"])
                index = get_or_create_index()
                console.print("[green]Index updated[/green]")

            elif user_input == "/show_index":
                logger.info("Showing index")
                get_index_inspector()(index)

            elif user_input.startswith("/plan "):
                goal = user_input.removeprefix("/plan ").strip()
                logger.info(f"Plan command received: {goal}")
                await handle_plan_command(goal)

            elif user_input == "/task_status":
                show_task_status()

            else:
                console.print("[yellow]Available commands:[/yellow]")
                console.print("/ask <question>       — Codebase RAG")
                console.print("/chat <question>      — General chat")
                console.print("/agent <task>         — Agent tools")
                console.print("/plan <goal>          — Planning")
                console.print("/task_status          — Task progress")
                console.print("/show_index           — Index details")
                console.print("/new_session          — New session")
                console.print("/switch <session_id>  — Resume session")
                console.print("/session              — Current session")
                console.print("/exit                 — Quit")
                console.print("/agent_github <task> — GitHub MCP")
                console.print("/agent_filesystem <task> — Filesystem MCP")
                console.print("/agent_all <task> — All MCP tools")


def run():
    asyncio.run(_run_async())


if __name__ == "__main__":
    run()