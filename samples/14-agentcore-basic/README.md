# Module 14: AgentCore Basic Deployment

Deploy Strands agents to production using Amazon Bedrock AgentCore. This module takes the AWS Solutions Architect agent from Module 3 and deploys it to a serverless, auto-scaling runtime.

![AgentCore Basic Architecture showing agent runtime with MCP servers and container deployment](images/agentcore-basic-architecture.png)

---

## What is AgentCore?

**Amazon Bedrock AgentCore** is a fully managed platform for deploying AI agents to production with:

- **Zero infrastructure management** — No EC2, Lambda, or container orchestration
- **Auto-scaling** — Handles traffic spikes automatically
- **Built-in observability** — OpenTelemetry tracing + CloudWatch logs
- **Session isolation** — Secure multi-tenant execution
- **Enterprise authentication** — IAM, JWT, or custom auth

## What Gets Deployed

| Component | AWS Service | Purpose |
|-----------|------------|---------|
| **Agent Runtime** | AgentCore | Hosts the Strands agent with Bedrock |
| **MCP Servers** | External | AWS Knowledge (HTTP) + Pricing (stdio) |
| **IAM Role** | IAM | Agent execution permissions |
| **Container Image** | ECR | Docker image with agent code |

---

## Prerequisites

- Python 3.11+
- AWS CLI configured with credentials
- Amazon Bedrock access enabled (Claude Sonnet 4.5 or equivalent)
- `uv` package manager ([installation](https://docs.astral.sh/uv/getting-started/installation/))

---

## Quick Start

### Step 1: Install dependencies

```bash
cd samples/14-agentcore-basic
uv venv && uv pip install -r requirements.txt
```

### Step 2: Run the deployment notebook

Open `deploy_agent.ipynb` in Jupyter, VS Code, or any notebook IDE and run all cells.

The notebook will:
1. Create an IAM execution role
2. Build and push a container image to ECR
3. Deploy the agent to AgentCore Runtime
4. Test the deployed agent

**Deployment takes 3-5 minutes.**

### Step 3: Test the agent

After deployment, test via the notebook or AWS CLI:

```bash
aws bedrock-agentcore invoke-agent-runtime \
    --agent-runtime-arn <RUNTIME_ARN from notebook> \
    --payload '{"prompt": "What is Amazon S3?"}' \
    --region us-east-1 /tmp/response.json && cat /tmp/response.json
```

---

## File Structure

```
14-agentcore-basic/
├── deploy_agent.ipynb          # Step-by-step deployment notebook
├── aws_architect_agent.py      # AgentCore Runtime entry point
├── agent_requirements.txt      # Runtime dependencies (deployed to AgentCore)
├── requirements.txt            # Local dependencies (notebook)
└── README.md                   # This file
```

---

## The Agent Code

`aws_architect_agent.py` wraps the Module 3 agent with `BedrockAgentCoreApp`:

```python
from bedrock_agentcore import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload, context=None):
    """Entry point for AgentCore Runtime invocations."""
    
    # Create agent with MCP tools
    agent = Agent(
        model=BedrockModel(region_name=_region),
        tools=[aws_knowledge, aws_pricing],
        system_prompt=SYSTEM_PROMPT
    )
    
    # Invoke and return
    result = agent(prompt)
    return {"response": str(result), "tools_used": [...]}
```

**Key differences from Module 3:**
- Module 3: Interactive `while True` loop
- Module 14: `@app.entrypoint` function invoked by AgentCore

---

## Deployment Process

The `bedrock-agentcore-starter-toolkit` handles:

1. **Container build** — Packages agent code + dependencies
2. **ECR push** — Uploads image to your AWS account
3. **Runtime creation** — Provisions AgentCore execution environment
4. **Configuration** — Sets env vars, IAM roles, observability

All infrastructure is managed by AWS — you only maintain the agent code.

---

## Observability

AgentCore automatically captures:

- **Request/response logs** in CloudWatch
- **OpenTelemetry traces** with span details
- **Tool call metrics** (count, duration, success rate)
- **Health status** (HEALTHY, HEALTHY_BUSY, UNHEALTHY)

View logs:

```bash
aws logs tail /aws/bedrock-agentcore/runtimes/<runtime-id>-DEFAULT --follow
```

---

## Cost

AgentCore is pay-per-use:

- **Invocations** — Charged per request
- **Compute** — Charged per second of execution
- **Storage** — ECR image storage (minimal)

See [AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/) for details.

---

## Troubleshooting

| Symptom | Resolution |
|---------|------------|
| `NoRegionError` | Set `AWS_DEFAULT_REGION=us-east-1` before running |
| Agent returns 500 error | Check CloudWatch logs under `/aws/bedrock-agentcore/runtimes/` |
| `AccessDeniedException` on Bedrock | Enable the model in [Bedrock console](https://console.aws.amazon.com/bedrock/home#/modelaccess) |
| IAM propagation errors | Wait 30s after role creation and retry |
| Container build fails | Ensure Docker is running locally |

---

## Cleanup

To delete all resources:

```bash
# Via notebook (run cleanup cell)
# Or via CLI:
aws bedrock-agentcore delete-agent-runtime --agent-runtime-id <runtime-id>
aws iam delete-role-policy --role-name strands-course-AgentCoreExecutionRole --policy-name AgentCorePermissions
aws iam delete-role --role-name strands-course-AgentCoreExecutionRole
```

---

## Key Takeaways

- **BedrockAgentCoreApp wraps your agent for production deployment**
- **@app.entrypoint defines the invocation handler**
- **AgentCore handles infrastructure, scaling, and observability**
- **Same agent logic works locally and in production**
- **Tool metrics help track usage and costs**

---

## Next Steps

In **Module 15**, you'll add **AgentCore Memory** to remember user preferences and facts across sessions.

---

## Additional Resources

- [Amazon Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock-agentcore/)
- [Strands Agents Deployment Guide](https://strandsagents.com/docs/user-guide/deploy/)
- [AgentCore Starter Toolkit](https://pypi.org/project/bedrock-agentcore-starter-toolkit/)
- [OpenTelemetry Integration](https://opentelemetry.io/)

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
