# Module 1: Gateway & Lambda Tools

Deploy the customer service tools as AWS Lambda functions and expose them through **AgentCore Gateway** as managed MCP endpoints — secure, scalable tool access with no servers to manage.

> MCP (Model Context Protocol) is an open standard for connecting agents to tools. Gateway handles IAM auth, rate limiting, and MCP protocol translation.

## Architecture

```
Agent → MCP Client → AgentCore Gateway → Lambda (lookup_customer)
                                        → Lambda (get_order_history)
                                        → Lambda (process_refund)
```

In Workshop 1 the tools ran in-process. Here each tool is a standalone Lambda function behind the Gateway.

## Files

| Path | Purpose |
|------|---------|
| `module-01-gateway.ipynb` | Walkthrough: review handlers, deploy, register with Gateway |
| `lambda_tools/*/handler.py` | One Lambda handler per tool |
| `tool_schemas/*.json` | MCP tool schemas registered with the Gateway |
| `cdk/stack.py` | CDK (Cloud Development Kit) stack: three Lambda functions |

## How do I deploy it?

Open `module-01-gateway.ipynb` in **VS Code** or **JupyterLab** for the walkthrough, then deploy the Lambdas from the `cdk/` directory:

```bash
cd cdk/
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cdk bootstrap   # first time only
cdk deploy
```

Then register the deployed Lambdas with an AgentCore Gateway using the `agentcore` CLI (see the notebook).

**Prerequisites:** AWS credentials, CDK installed (`npm install -g aws-cdk`).

## What's next

**[Module 2: MCP IAM Client](../02-mcp-iam-client/)** connects a Strands agent to these Gateway tools over authenticated MCP.
