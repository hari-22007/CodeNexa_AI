from langchain_mcp_adapters.client import MultiServerMCPClient

from codenexa_ai.mcp.codenexa_mcp_config import (
    load_codenexa_mcp_configs,
)
from codenexa_ai.observability.logger import get_logger


logger = get_logger(__name__)


async def get_codenexa_mcp_tools(
    server_names=None
) -> list:
    """Load tools from selected MCP servers."""

    configs = load_codenexa_mcp_configs()

    if server_names is not None:
        unknown = set(server_names) - set(configs)

        if unknown:
            raise ValueError(
                f"Unknown MCP servers: {sorted(unknown)}"
            )

        configs = {
            name: config
            for name, config in configs.items()
            if name in server_names
        }

    if not configs:
        return []

    logger.info(
        f"Connecting to MCP servers: {list(configs.keys())}"
    )

    client = MultiServerMCPClient(configs)
    tools = await client.get_tools()

    logger.info(f"Loaded {len(tools)} MCP tools")

    return tools