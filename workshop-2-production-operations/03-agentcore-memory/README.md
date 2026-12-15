# Module 3: AgentCore Memory

Wire the AgentCore Memory resource from Module 1 into the agent with the Strands **memory manager**. AgentCore extracts facts and preferences from conversations, and the agent recalls them in future sessions.

## Two memory layers

| Layer | Scope | Example |
|-------|-------|---------|
| Short-term | Within a session | Conversation events |
| Long-term | Across sessions | Extracted facts and preferences |

Long-term memory uses extraction strategies (created by the Module 1 CDK stack):
- **`SEMANTIC`** — factual statements ("Sarah's order was delayed") in `/users/{actorId}/facts`
- **`USER_PREFERENCE`** — preferences ("Customer prefers email communication") in `/users/{actorId}/preferences`

## Files

| File | Purpose |
|------|---------|
| `module-03-memory.ipynb` | Walkthrough: find the resource, configure the memory manager, test recall in a new session |
| `agent_with_memory.py` | Standalone agent using `MemoryManager` with AgentCore memory stores |

## How do I run it?

**Prerequisites:** Module 2 completed (agent connected to Gateway tools), Python 3.12+.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export AWS_REGION=us-east-1                                  # same Region as Module 1
export AGENTCORE_GATEWAY_URL="<GatewayUrl output>"
export BEDROCK_AGENTCORE_MEMORY_ID="<MemoryId output>"
```

Then open `module-03-memory.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom, or run `python agent_with_memory.py`. Long-term extraction runs on the AgentCore side and takes about a minute; the notebook waits for it before starting the new session.

## Key concept

```python
from bedrock_agentcore.memory.integrations.strands.memorystore import create_agentcore_memory_stores
from strands.memory import MemoryManager

stores = create_agentcore_memory_stores(
    memory_id=MEMORY_ID, actor_id="customer-sarah", session_id="session-001",
    namespaces=[{"namespace": "/users/{actorId}/facts", "writable": True},
                {"namespace": "/users/{actorId}/preferences"}],
    extraction=True, region_name=REGION,
)
agent = Agent(tools=[gateway_mcp], memory_manager=MemoryManager(stores=stores))
```

Both stores recall; only the `writable` one sends turns to AgentCore, and the Memory's strategies decide where extracted records land. This is the current [AgentCore Memory Store](https://strandsagents.com/docs/integrations/memory-stores/agentcore-memory-store/) integration for long-term memory. Earlier versions of this module used `AgentCoreMemorySessionManager`; for restoring conversation history, pair the memory manager with a session manager such as `SnapshotSessionManager`.

## What's next

**[Module 4: Observability](../04-observability/)** explores the traces, metrics, and logs AgentCore captures automatically.
