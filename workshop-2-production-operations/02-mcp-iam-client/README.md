# Module 2: MCP IAM Client

Connect a Strands agent to the Gateway tools using an IAM-authenticated MCP client. This replaces local tool imports with secure, remote tool access over the MCP protocol.

## How it works

```
Strands Agent → MCPClient → aws_iam_streamablehttp_client → AgentCore Gateway → Lambda tools
                              (SigV4 signing, in-process)      (MCP server)
```

Your existing AWS credentials handle authentication via SigV4 — no API keys to manage. The agent discovers available tools automatically. The signing client comes from the [`mcp-proxy-for-aws`](https://github.com/aws/mcp-proxy-for-aws) package and runs inside your Python process, so there is no `uvx` subprocess.

## Files

| File | Purpose |
|------|---------|
| `module-02-mcp-iam.ipynb` | Walkthrough: configure the client, discover tools, run the agent |
| `connect_gateway.py` | Standalone script that wires the MCP client into an agent |

## How do I run it?

**Prerequisites:** Module 1 deployed (`CustomerServiceToolsStack`), Python 3.12+, and an AWS identity allowed to call `bedrock-agentcore:InvokeGateway` on the Gateway.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export AWS_REGION=us-east-1                                   # same Region as Module 1
export AGENTCORE_GATEWAY_URL="<GatewayUrl output from Module 1>"   # https://<gateway-id>.gateway.bedrock-agentcore.<region>.amazonaws.com/mcp
```

Then open `module-02-mcp-iam.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom (it falls back to the stack output when `AGENTCORE_GATEWAY_URL` is not set), or run the script:

```bash
python connect_gateway.py
```

## Key concept

```python
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands.tools.mcp import MCPClient

gateway_mcp = MCPClient(lambda: aws_iam_streamablehttp_client(
    endpoint=GATEWAY_URL, aws_region=REGION, aws_service="bedrock-agentcore"))
agent = Agent(tools=[gateway_mcp])   # remote tools used exactly like local ones
```

Gateway names each tool `<target>___<tool>` (for example `lookup-customer___lookup_customer`).

## What's next

**[Module 3: AgentCore Memory](../03-agentcore-memory/)** adds short-term and long-term memory to the agent.
