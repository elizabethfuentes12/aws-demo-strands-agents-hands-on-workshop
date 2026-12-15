# Module 1: Gateway & Lambda Tools

Deploy the customer service tools as AWS Lambda functions and expose them through **AgentCore Gateway** as managed MCP endpoints — secure, scalable tool access with no servers to manage.

> MCP (Model Context Protocol) is an open standard for connecting agents to tools. Gateway handles IAM auth, rate limiting, and MCP protocol translation.

The whole backend for Workshop 2 is one CDK stack built with the AgentCore L2 constructs, which are stable in `aws-cdk-lib` (`aws_cdk.aws_bedrockagentcore`).

## Architecture

```
Agent → MCP Client → AgentCore Gateway → Lambda (lookup_customer)
        (SigV4)      (IAM authorizer)  → Lambda (get_order_history)
                                        → Lambda (process_refund)

Agent → AgentCore Memory (semantic facts + user preferences, used in Module 3)
```

In Workshop 1 the tools ran in-process. Here each tool is a standalone Lambda function behind the Gateway.

## Files

| Path | Purpose |
|------|---------|
| `module-01-gateway.ipynb` | Walkthrough: review handlers, deploy, read the stack outputs, test the Lambdas |
| `lambda_tools/*/handler.py` | One Lambda handler per tool |
| `tool_schemas/*.json` | MCP tool schemas registered with the Gateway |
| `cdk/stack.py` | CDK (Cloud Development Kit) stack: Gateway with IAM auth, three Lambda targets, Memory |

## What does the stack create?

| Resource | Details |
|----------|---------|
| `agentcore.Gateway` | MCP protocol, `GatewayAuthorizer.using_aws_iam()` (callers sign with SigV4) |
| 3 Lambda functions | Python 3.13, ARM64, 128 MB, one log group each (1-week retention, deleted on destroy) |
| 3 Gateway targets | `gateway.add_lambda_target(...)` with the schemas in `tool_schemas/`. The Gateway role gets `lambda:InvokeFunction` on these three functions only |
| `agentcore.Memory` | Semantic strategy → `/users/{actorId}/facts`, user-preference strategy → `/users/{actorId}/preferences`, 7-day short-term expiry |

Stack outputs: `GatewayUrl`, `GatewayId`, `GatewayArn`, `MemoryId`, `LookupCustomerArn`, `GetOrderHistoryArn`, `ProcessRefundArn`.

## How do I deploy it?

**Prerequisites:** AWS credentials, Python 3.12+, Node.js 22+ and the CDK CLI (`npm install -g aws-cdk@2.1150.0`). Use one Region where AgentCore Gateway and Memory are both available ([AgentCore Regions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html)), for example `us-east-1`, and keep it for every module.

```bash
export AWS_REGION=us-east-1
cd cdk/
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cdk bootstrap   # first time per account and Region
cdk deploy
```

Then open `module-01-gateway.ipynb` in **VS Code** or **JupyterLab** to inspect the Gateway, test the Lambdas, and print the environment variables for Modules 2 and 3:

```bash
export AGENTCORE_GATEWAY_URL="<GatewayUrl output>"
export BEDROCK_AGENTCORE_MEMORY_ID="<MemoryId output>"
```

## How do I delete everything?

After Module 6, from the `cdk/` folder:

```bash
cdk destroy
```

This removes the Gateway, its targets, the Lambdas and their log groups, the Memory, and the IAM roles.

## What's next

**[Module 2: MCP IAM Client](../02-mcp-iam-client/)** connects a Strands agent to these Gateway tools over authenticated MCP.
