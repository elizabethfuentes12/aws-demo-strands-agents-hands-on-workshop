# Module 3: AgentCore Memory

Create an AgentCore Memory resource and wire short-term and long-term memory into the agent. It extracts facts and preferences from conversations and recalls them in future sessions.

## Two memory layers

| Layer | Scope | Example |
|-------|-------|---------|
| Short-term | Within a session | Current conversation history |
| Long-term | Across sessions | Extracted facts and preferences |

Long-term memory uses extraction strategies:
- **`SEMANTIC`** — factual statements ("Sarah's order was delayed")
- **`USER_PREFERENCE`** — preferences ("Customer prefers email communication")

## Files

| File | Purpose |
|------|---------|
| `module-03-memory.ipynb` | Walkthrough: create the resource, configure the session manager, test recall |
| `agent_with_memory.py` | Standalone agent using `AgentCoreMemorySessionManager` |

## How do I run it?

Open `module-03-memory.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom. Set the Gateway and memory IDs first:

```bash
export AGENTCORE_GATEWAY_URL="<your-gateway-endpoint>"
export BEDROCK_AGENTCORE_MEMORY_ID="<your-memory-id>"
```

**Prerequisites:** Module 2 completed (agent connected to Gateway tools).

## Key concept

```python
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager

session_manager = AgentCoreMemorySessionManager(agentcore_memory_config=config, region_name=REGION)
agent = Agent(tools=[gateway_mcp], session_manager=session_manager)
```

## What's next

**[Module 4: Observability](../04-observability/)** explores the traces, metrics, and logs AgentCore captures automatically.
