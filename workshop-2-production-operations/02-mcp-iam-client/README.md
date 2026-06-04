# Module 2: MCP IAM Client

Connect a Strands agent to the Gateway tools using an IAM-authenticated MCP client. This replaces local tool imports with secure, remote tool access over the MCP protocol.

## How it works

```
Strands Agent → MCPClient → mcp-proxy-for-aws → AgentCore Gateway → Lambda tools
                  (IAM auth)     (transport)        (MCP server)
```

Your existing AWS credentials handle authentication via SigV4 — no API keys to manage. The agent discovers available tools automatically.

## Files

| File | Purpose |
|------|---------|
| `module-02-mcp-iam.ipynb` | Walkthrough: configure the client, discover tools, run the agent |
| `connect_gateway.py` | Standalone script that wires the MCP client into an agent |

## How do I run it?

Open `module-02-mcp-iam.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom. Set your Gateway endpoint first:

```bash
export AGENTCORE_GATEWAY_URL="<your-gateway-endpoint-from-module-1>"
```

**Prerequisites:** Module 1 completed (Lambdas deployed, Gateway created).

## Key concept

```python
from strands.tools.mcp import MCPClient

gateway_mcp = MCPClient(command="uvx", args=["mcp-proxy-for-aws@latest", GATEWAY_URL, "--metadata", "AWS_REGION=us-east-1"])
agent = Agent(tools=[gateway_mcp])   # remote tools used exactly like local ones
```

## What's next

**[Module 3: AgentCore Memory](../03-agentcore-memory/)** adds short-term and long-term memory to the agent.
