# Module 3: MCP Tools

Connecting AI agents to external tool servers using the Model Context Protocol (MCP) - the standard for agent-tool integration.

![MCP architecture showing agent, MCP client, remote HTTP server, local stdio server, and tool execution flow](images/mcp-architecture-flow.svg)

---

## What You'll Learn

- **MCP Protocol** - Standard for connecting agents to tool servers (HTTP, stdio)
- **Remote MCP servers** - Connect to hosted tool APIs via HTTPS
- **Local MCP servers** - Spawn local tool processes via stdio
- **Tool discovery** - How agents automatically discover available tools
- **Tool execution control** - Sequential vs concurrent execution patterns
- **Community tools** - Use pre-built tools from `strands-agents-tools`

---

## Files

| File | Purpose |
|------|---------|
| [mcp_http.py](mcp_http.py) | Connect to remote AWS Knowledge MCP server (HTTP) and local AWS Pricing server (stdio) |
| [tool_executor.py](tool_executor.py) | Control tool execution order: sequential vs concurrent |
| [community_tools.py](community_tools.py) | Use pre-built tools from the community package |

---

## Quick Start

```bash
# Install Strands and community tools
pip install strands-agents strands-agents-tools

# Run the MCP examples
python3 mcp_http.py
python3 tool_executor.py
python3 community_tools.py
```

**Prerequisites:** Python 3.10+, AWS credentials configured (for pricing MCP server).

---

## How MCP Works

MCP (Model Context Protocol) standardizes how AI agents discover and call external tools. Instead of hardcoding tool implementations in your agent code, you connect to MCP servers that expose tools over HTTP or stdio.

**Architecture:**

1. **Agent** - Your AI agent (powered by Strands)
2. **MCP Client** - Strands SDK component that communicates with MCP servers
3. **MCP Server** - Hosts tools and exposes them via HTTP or stdio
4. **Tool Discovery** - Agent automatically discovers available tools from connected servers
5. **Tool Execution** - Agent decides when to call tools and receives results

**Two server types:**

- **Remote (HTTP/HTTPS)** - Hosted tool APIs you connect to over the network
- **Local (stdio)** - Local processes spawned as subprocesses (e.g., `uvx` commands)

---

## Example: Connect to Remote and Local MCP Servers

```python
from mcp import stdio_client, StdioServerParameters
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.tools.mcp import MCPClient

# Remote MCP server (HTTP)
aws_knowledge = MCPClient(
    lambda: streamablehttp_client("https://knowledge-mcp.global.api.aws"),
    prefix="knowledge"
)

# Local MCP server (stdio)
aws_pricing = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="uvx",
        args=["awslabs.aws-pricing-mcp-server@latest"],
        env={
            "AWS_PROFILE": os.environ.get("AWS_PROFILE", "default"),
            "AWS_REGION": os.environ.get("AWS_REGION", "us-east-1"),
        }
    )),
    prefix="pricing"
)

agent = Agent(tools=[aws_knowledge, aws_pricing])
agent("How much does Lambda cost in us-east-1?")
```

The agent automatically discovers tools from both servers and uses them as needed.

---

## Remote MCP Servers (HTTP/HTTPS)

Remote MCP servers are hosted APIs that expose tools over HTTP. The AWS Knowledge MCP server provides tools for AWS documentation, best practices, and architecture guidance.

**Benefits:**
- No local installation required
- Centrally maintained and updated
- Can serve multiple agents simultaneously

**Connection pattern:**

```python
from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp import MCPClient

mcp_client = MCPClient(
    lambda: streamablehttp_client("https://your-mcp-server.com"),
    prefix="server_name"
)
```

---

## Local MCP Servers (stdio)

Local MCP servers run as subprocesses and communicate via stdio (standard input/output). The AWS Pricing MCP server runs locally but fetches real-time pricing data from AWS.

**Benefits:**
- Full control over server lifecycle
- Can access local file system or resources
- Useful for private or custom tools

**Connection pattern:**

```python
from mcp import stdio_client, StdioServerParameters
from strands.tools.mcp import MCPClient

mcp_client = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="uvx",
        args=["package-name@latest"],
        env={"KEY": "value"}
    )),
    prefix="server_name"
)
```

The `uvx` command spawns the server as a subprocess. The agent communicates with it via stdin/stdout.

---

## Tool Execution Control

By default, agents execute multiple tool calls concurrently for speed. For workflows where tool order matters, use `SequentialToolExecutor`.

**Sequential execution:**

```python
from strands import Agent, tool
from strands.tools.executors import SequentialToolExecutor

@tool
def step_one() -> str:
    """Perform the first step of the workflow."""
    return "Step one complete - file created."

@tool
def step_two() -> str:
    """Perform the second step that depends on step one."""
    return "Step two complete - file processed."

agent = Agent(
    tools=[step_one, step_two],
    tool_executor=SequentialToolExecutor(),
)
agent("Run step one and then step two.")
```

The agent will execute `step_one` before `step_two`, guaranteeing order.

**When to use sequential:**
- Tool calls have dependencies (step 2 requires step 1's output)
- External API has rate limits (can't parallelize)
- Debugging tool execution order

**When to use concurrent (default):**
- Tools are independent
- Speed is critical
- No ordering requirements

---

## Community Tools

The `strands-agents-tools` package is a **separate package** (not included in `strands-agents`) that provides pre-built tools for common tasks.

**Installation:**

```bash
pip install strands-agents-tools
```

**Available tools:**
- `calculator` - Mathematical calculations
- `file_read` - Read file contents
- `shell` - Execute shell commands
- `http_request` - Make HTTP requests
- `current_time` - Get current time
- `web_search` - Search the web

**Usage:**

```python
from strands import Agent
from strands_tools import calculator, file_read, shell, http_request

agent = Agent(tools=[calculator, file_read, shell, http_request])
agent("What is 2 + 2, and what's in README.md?")
```

The agent automatically decides which tools to use based on the user's question.

---

## Key Concepts

### MCP Tool Discovery

When you connect an MCP server to an agent, the agent:

1. Queries the server for available tools
2. Reads tool schemas (name, description, parameters)
3. Adds tools to its available tool set
4. Uses LLM to decide when to call each tool

You never manually register MCP tools - the agent discovers them automatically.

### Tool Prefixes

The `prefix` parameter namespaces tools from different servers:

```python
MCPClient(lambda: streamablehttp_client("https://..."), prefix="knowledge")
```

This prefixes all tools from that server with `knowledge_` to avoid naming conflicts.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `424 Timeout` error on MCP tool calls | Tool took longer than 7 seconds. Use async patterns or increase timeout. |
| `ModuleNotFoundError: No module named 'mcp'` | Install MCP client: `pip install mcp` |
| `ModuleNotFoundError: No module named 'strands_tools'` | Install community tools: `pip install strands-agents-tools` |
| Local MCP server fails to spawn | Check that `uvx` is installed and the package name is correct |
| Agent doesn't use MCP tools | Check tool docstrings are clear. Use `agent.tools` to inspect discovered tools. |

---

## Next Steps

Continue to [Module 4: Callbacks & Streaming](../04-callbacks-streaming/README.md) to learn how to stream agent responses in real-time and integrate with FastAPI for web applications.

---

## Resources

- [Model Context Protocol Specification](https://modelcontextprotocol.io)
- [Strands MCP Documentation](https://strandsagents.com/latest/tools/mcp/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [AWS Knowledge MCP Server](https://knowledge-mcp.global.api.aws)
- [AWS Pricing MCP Server](https://github.com/awslabs/aws-pricing-mcp-server)
- [Strands Community Tools](https://github.com/strands-agents/tools-python)

## FAQ

**What is MCP and why should I use it?**

MCP (Model Context Protocol) standardizes how agents connect to external tools. Instead of writing custom integrations for each API, you connect to MCP servers that expose tools in a standard format. This makes tools reusable across agents and frameworks.

**What's the difference between HTTP and stdio MCP servers?**

HTTP MCP servers are hosted remotely and you connect over the network (like AWS Knowledge server). Stdio servers run locally as subprocesses (like AWS Pricing server spawned with `uvx`). Use HTTP for centralized services, stdio for local or private tools.

**Why do I get 424 timeout errors?**

MCP tools have a 7-second timeout by default. If your tool takes longer, use async patterns or the `handleId` pattern (covered in advanced modules) to return immediately and process in the background.

**Are community tools part of Strands?**

No. `strands-agents-tools` is a **separate package** you must install (`pip install strands-agents-tools`). It's not included in the base `strands-agents` framework.

**Can I create my own MCP server?**

Yes. MCP servers can be built in any language that supports HTTP or stdio. See the MCP specification for implementation details.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
