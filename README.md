# YAML Multi-Agent Orchestration Engine

A declarative AI agent workflow system that enables you to define and execute multi-agent pipelines using simple YAML configuration files.

[Run the offline example](#offline-example) · [Run with an LLM](#-quick-start) · [Example execution logs](#sample-verbose-output)

## 🏗️ Architecture
```
USER / CLI
│
│  python run.py workflow.yaml --query "User Task"
▼
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION ENGINE                     │
│                                                             │
│  • Parses YAML workflows                                    │
│  • Decides execution pattern                                │
│    (sequential / parallel / hierarchical)                   │
│  • Central controller for memory + tools                    │
│                                                             │
│  → Agents NEVER talk directly                               │
│  → Agents NEVER access memory directly                      │
│  → Agents NEVER call tools directly                         │
└───────────────┬───────────────────────────────┬─────────────┘
                │                               │
                │                               │
                ▼                               ▼
        ┌──────────────┐               ┌──────────────┐
        │    AGENT A   │               │    AGENT B   │
        │ (Role+Goal)  │               │ (Role+Goal)  │
        │               │               │               │
        │ • Receives final prompt       │ • Receives final prompt
        │ • Executes LLM reasoning      │ • Executes LLM reasoning
        │ • Requests tools via orch.    │ • Requests tools via orch.
        │ • Returns output to orch.     │ • Returns output to orch.
        └───────┬──────┘               └───────┬──────┘
                │                               │
                └──────────────┬────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR (CORE)                      │
│                                                             │
│  • Stores outputs in short-term workflow memory             │
│  • Creates embeddings for long-term memory                  │
│  • Injects shared context into next agents                  │
│                                                             │
│  Tool Flow:                                                  │
│   Agent → Orchestrator → MCP Server → Orchestrator → Agent  │
└───────────────┬─────────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│                  VECTOR DATABASE (ChromaDB)                 │
│                                                             │
│  • Long-term memory                                         │
│  • Semantic embeddings (meaning-based)                      │
│  • Cross-session learning                                   │
│                                                             │
│  Queried ONLY by orchestrator                               │
└─────────────────────────────────────────────────────────────┘
                ▲
                │
┌─────────────────────────────────────────────────────────────┐
│               SHORT-TERM WORKFLOW MEMORY                    │
│                                                             │
│  • In-memory (RAM)                                          │
│  • Lives for one execution                                  │
│  • Shared context across agents                             │
└─────────────────────────────────────────────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────┐
│                        MCP SERVER                           │
│                                                             │
│  • Exposes tools via Model Context Protocol                  │
│  • API calls, DB queries, filesystem, etc                   │
│                                                             │
│  Accessed ONLY through Orchestrator                         │
└─────────────────────────────────────────────────────────────┘
## Offline example

From the repository root, install these dependencies in a Python 3.12 virtual environment.

```sh
python -m pip install pyyaml pydantic pydantic-settings python-dotenv httpx anthropic openai
python -m examples.offline_review
python -m examples.offline_review --fail-editor
```

The example parses [a three-step YAML workflow](examples/offline-review.yaml) and runs the normal sequential executor with deterministic agents. It uses temporary JSON memory, makes no API calls, and requires no API keys.

The first run exits with code 0 and lists `reviewer`, `editor`, and `publisher` as completed. The second exits with code 1, identifies a timeout in step 2, and lists only `reviewer`. The example confirms that JSON history was saved before cleaning up its temporary directory.

### When a workflow step fails

- **Sequential.** The first error stops the workflow, skips later steps, and records the failed step. Completed outputs remain in the execution result and saved history.
- **Parallel.** The executor waits for all branches. A branch error fails the run and skips the aggregator. Outputs from branches that already succeeded remain available for diagnosis.
- **CLI.** A failed execution returns exit code 1. Run with `--verbose` for the execution log. The normal CLI saves JSON history under `memory/<workflow_id>.json`.

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone and navigate to project
git clone https://github.com/viveksarathe/YAML-based-Multi-Agent-AI-orchestrator-Engine.git
cd YAML-based-Multi-Agent-AI-orchestrator-Engine

# Install dependencies
pip install -r requirements.txt

# Set your API key (choose one)
echo 'GOOGLE_API_KEY=your-gemini-api-key' > .env
# OR
echo 'OPENAI_API_KEY=your-openai-api-key' > .env
```

### 2. Run a Workflow

```bash
# Basic execution
python3 run.py examples/sequential.yaml --query "Tell me about AI"

# Parallel workflow
python3 run.py examples/parallel.yaml --query "Design a todo app"
```

---

## 📊 Viewing Execution Logs

To see detailed logs of what happens during the generation process, use the `--verbose` flag:

```bash
python3 run.py examples/sequential.yaml --query "Tell me about AI" --verbose
```

### Sample Verbose Output

```
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Time                ┃ Event                     ┃ Agent      ┃ Details    ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ 2026-01-18T10:13:19 │ vector_memory_initialized │ -          │            │
│ 2026-01-18T10:13:19 │ orchestrator_initialized  │ -          │            │
│ 2026-01-18T10:13:19 │ execution_start           │ -          │            │
│ 2026-01-18T10:13:19 │ sequential_start          │ -          │            │
│ 2026-01-18T10:13:19 │ step_start                │ researcher │            │
│ 2026-01-18T10:13:19 │ agent_start               │ researcher │            │
│ 2026-01-18T10:13:31 │ output_stored             │ researcher │ 9407 chars │
│ 2026-01-18T10:13:31 │ facts_stored              │ researcher │            │
│ 2026-01-18T10:13:31 │ agent_complete            │ researcher │ 9407 chars │
│ 2026-01-18T10:13:31 │ step_complete             │ researcher │ 9407 chars │
│ 2026-01-18T10:13:31 │ step_start                │ writer     │            │
│ 2026-01-18T10:13:31 │ agent_start               │ writer     │            │
│ 2026-01-18T10:13:38 │ output_stored             │ writer     │ 2828 chars │
│ 2026-01-18T10:13:39 │ agent_complete            │ writer     │ 2828 chars │
│ 2026-01-18T10:13:39 │ step_complete             │ writer     │ 2828 chars │
│ 2026-01-18T10:13:39 │ sequential_complete       │ -          │            │
│ 2026-01-18T10:13:39 │ execution_complete        │ -          │            │
│ 2026-01-18T10:13:39 │ memory_saved              │ -          │            │
└─────────────────────┴───────────────────────────┴────────────┴────────────┘
```

### Log Events Explained

| Event | Description |
|-------|-------------|
| `vector_memory_initialized` | Vector database for persistent memory is ready |
| `orchestrator_initialized` | Workflow engine is set up |
| `execution_start` | Workflow execution begins |
| `agent_start` | An agent starts processing |
| `output_stored` | Agent output saved to memory |
| `facts_stored` | Key facts extracted and stored |
| `agent_complete` | Agent finished processing |
| `execution_complete` | Entire workflow completed |
| `memory_saved` | All data persisted to disk |

---

## 📁 Log Storage Locations

| Location | Description |
|----------|-------------|
| `memory/` | Workflow execution history and agent outputs |
| `vector_db/` | Semantic vector embeddings for persistent memory |

---

## 🛠️ CLI Commands

```bash
# Run workflow
python3 run.py <yaml_file> --query "your query"

# Run with verbose logs
python3 run.py <yaml_file> --query "your query" --verbose

# Validate YAML only (no execution)
python3 run.py --validate <yaml_file>

# Start API server
python3 run.py --server
```

---

## 🔑 Supported Models

| Provider | Model | Environment Variable |
|----------|-------|---------------------|
| Google | gemini-2.5-flash | `GOOGLE_API_KEY` |
| OpenAI | gpt-4o | `OPENAI_API_KEY` |
| Anthropic | claude-sonnet-4-20250514 | `ANTHROPIC_API_KEY` |

---

## 📄 Example YAML Structure

```yaml
agents:
  - id: researcher
    role: Research Assistant
    model: gemini
    goal: Find key insights
    instruction: |
      Analyze the topic and provide findings.

  - id: writer
    role: Content Writer
    model: gemini
    goal: Write engaging content
    instruction: |
      Create a summary from the research.

workflow:
  type: sequential
  steps:
    - agent: researcher
    - agent: writer

models:
  gemini:
    provider: google
    model: gemini-2.5-flash
    max_tokens: 4096
    temperature: 0.7
```

---

## 🚀 MCP Tools Integration

To use MCP (Model Context Protocol) tools:

### Terminal 1: Start MCP Server
```bash
python3 mcp_server.py
```

### Terminal 2: Run Tool-Enabled Workflow
```bash
python3 run.py examples/submission/03_tool_enabled_data_analysis.yaml --query "Analyze Q4 sales data"
```
