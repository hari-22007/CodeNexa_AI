# CodeNexa AI

An agentic AI-powered coding assistant that combines Retrieval-Augmented Generation (RAG), hybrid code search, MCP tools, and task orchestration in an interactive command-line interface.

## Overview

CodeNexa AI helps developers understand codebases, retrieve relevant source code, interact with external tools, and plan development tasks using large language models.

## Key Features

- **Codebase RAG:** Index and retrieve relevant source code.
- **Hybrid Retrieval:** Combine semantic and keyword-based retrieval.
- **AI Agents:** Execute tasks using available tools.
- **MCP Integration:** Connect GitHub and filesystem tools.
- **Task Planning:** Plan goals and monitor task progress.
- **Session Management:** Create and switch between conversation sessions.
- **Semantic Caching:** Redis-based caching configuration.
- **Configurable Models:** Separate LLM and embedding provider settings.
- **Code Parsing:** Source code parsing using Tree-sitter.

## System Architecture

```mermaid
flowchart TD
    U[User] --> CLI[CodeNexa CLI]
    CLI --> O[Agent Orchestrator]
    CLI --> R[RAG Query Handler]
    CLI --> P[Task Planner]
    O --> L[LLM Provider]
    O --> MCP[MCP Servers]
    MCP --> GH[GitHub]
    MCP --> FS[Filesystem]
    R --> RET[Hybrid Retriever]
    RET --> Q[Qdrant Vector Store]
    SRC[Source Code] --> IDX[Code Indexer]
    IDX --> Q
    IDX --> E[Embedding Provider]
    O --> M[Session Memory]
    P --> T[Task Execution]
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Agent Framework | LangChain |
| Workflow & Checkpointing | LangGraph |
| LLM Provider | Groq (current configuration) |
| LLM Model | openai/gpt-oss-120b |
| Embeddings | Google Gemini |
| Vector Database | Qdrant |
| Alternative Vector Store | ChromaDB |
| Code Parsing | Tree-sitter |
| MCP | GitHub and Filesystem |
| CLI | Rich |
| Persistence | SQLite |
| Dependency Management | Poetry |

## Installation

### Prerequisites

- Python 3.12
- Poetry
- Node.js and npm (for MCP servers)
- Qdrant instance
- Groq and Google API credentials for the current configuration

### 1. Clone the repository

```bash
git clone https://github.com/hari-22007/CodeNexa_AI.git
cd CodeNexa_AI
```

### 2. Install dependencies

```bash
poetry install
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
GITHUB_TOKEN=your_github_token
```

Configure the values according to your provider setup.

Never commit your `.env` file or real API credentials.

### 4. Run CodeNexa

```bash
poetry run codenexa
```

## Configuration

The `config.yaml` file controls the main project settings.

```yaml
llm:
  provider: groq
  model: openai/gpt-oss-120b

embeddings:
  provider: google
  model: gemini-embedding-001
  dims: 768

vector_store:
  provider: qdrant
  retrieval_mode: hybrid
```

Additional settings include:

- Semantic caching
- Task database
- Conversation memory
- Skills directory
- ChromaDB
- Elasticsearch

## CLI Commands

| Command | Description |
|---|---|
| `/ask <question>` | Ask questions about the indexed codebase |
| `/chat <question>` | General LLM conversation |
| `/agent <task>` | Run an agent task |
| `/agent_github <task>` | Use GitHub MCP tools |
| `/agent_filesystem <task>` | Use filesystem MCP tools |
| `/agent_all <task>` | Enable both MCP servers |
| `/plan <goal>` | Start task planning |
| `/task_status` | View task progress |
| `/show_index` | Inspect the index |
| `/reindex` | Rebuild the codebase index |
| `/new_session` | Start a new session |
| `/switch <session_id>` | Switch sessions |
| `/session` | Display current session |
| `/exit` | Exit the application |

## Example Usage

### Codebase understanding

```text
/ask Explain the overall architecture of this project.
```

### GitHub agent

```text
/agent_github Explain what tools are available from the GitHub MCP server.
```

### Filesystem agent

```text
/agent_filesystem List the main project files.
```

### Task planning

```text
/plan Improve the codebase documentation.
```

## Project Structure

```text
CodeNexa_AI/
├── codenexa_ai/
│   ├── agent/
│   ├── cache/
│   ├── context/
│   │   ├── indexers/
│   │   └── retrievers/
│   ├── llm/
│   ├── mcp/
│   ├── memory/
│   ├── observability/
│   ├── skills/
│   ├── tasks/
│   ├── tools/
│   ├── config.py
│   ├── main.py
│   └── codenexa_mcp_servers.json
├── config.yaml
├── pyproject.toml
├── poetry.lock
└── README.md
```

## Security and Local Data

Environment variables, local memory databases, virtual environments, and generated cache files are excluded using `.gitignore`.

## Project Status

Version: 0.1.0

CodeNexa AI is an actively developed project exploring agentic AI engineering, codebase retrieval, and tool-integrated workflows.