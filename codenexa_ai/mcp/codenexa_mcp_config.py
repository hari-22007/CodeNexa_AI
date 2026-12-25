import os
import re
import json
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

_CONFIG_PATH = Path(__file__).resolve().parents[2] / "codenexa_mcp_servers.json"


def load_codenexa_mcp_configs() -> dict:
    """Return MCP server configurations with environment variables resolved.

    CWD is injected at load time so ${CWD} in the config resolves to the
    directory from which CodeNexa AI was launched.
    """
    os.environ.setdefault("CWD", str(Path.cwd()))

    raw = json.loads(_CONFIG_PATH.read_text())

    # Replace ${VAR} placeholders with actual environment variable values
    resolved = re.sub(
        r"\$\{(\w+)\}",
        lambda m: os.getenv(m.group(1), ""),
        json.dumps(raw),
    )

    return json.loads(resolved).get("mcp_servers", {})