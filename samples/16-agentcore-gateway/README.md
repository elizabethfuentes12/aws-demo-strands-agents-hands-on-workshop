# Module 16: AgentCore Gateway with Semantic Routing

Deploy an AWS Solutions Architect agent with **AgentCore Gateway** that uses **semantic routing** to automatically match user queries to the right Lambda tool - without requiring explicit tool names.

![AgentCore Gateway Architecture showing semantic routing between agent, gateway, and Lambda tools](images/agentcore-gateway-architecture.png)

---

## Overview

This module demonstrates AgentCore Gateway's semantic search capability. The Gateway analyzes tool descriptions and user queries to intelligently route requests to the appropriate Lambda function based on intent.

### Key Concept: Semantic Routing

Traditional tool routing requires explicit function calls:
```python
# Traditional approach
agent.call_tool("parse_arn", {"arn": "arn:aws:s3:::my-bucket"})
```

With Gateway semantic routing, users ask naturally:
```
"What service is this ARN for: arn:aws:s3:::my-bucket?"
↓
Gateway semantically matches to parse_arn tool
↓
Tool executes and returns result
```

**No tool names needed** - Gateway understands intent from context.

## Architecture

```
┌─────────────┐
│ User Query  │ "What service is this ARN?"
└──────┬──────┘
       │
       ↓
┌─────────────────────┐
│  Agent (AgentCore)  │
└──────┬──────────────┘
       │
       ↓
┌──────────────────────────────┐
│  Gateway (SEMANTIC routing)  │
│  Analyzes:                   │
│  - Tool descriptions         │
│  - User query semantics      │
│  - Keyword matching          │
└──────┬───────────────────────┘
       │
       ↓ Routes to best match
┌──────────────────┐
│ Lambda: parse_arn│
│ (MCP Tool)       │
└──────────────────┘
```

## Tools Included

### 1. **parse_arn**
Parse and analyze AWS ARN (Amazon Resource Name) strings.

**Semantic keywords:** ARN, Amazon Resource Name, parse, service, region, account, resource type

**Example queries:**
- "What service is this ARN for?"
- "Parse this ARN: arn:aws:lambda:us-east-1:123456789012:function:my-function"
- "Which region is this resource in?"

### 2. **calculate_subnet_cidr**
Calculate subnet CIDR ranges and network addressing for VPC design.

**Semantic keywords:** VPC, subnet, CIDR, network, IP address, split, addressing

**Example queries:**
- "How do I split my 10.0.0.0/16 VPC into 4 subnets?"
- "Calculate subnet ranges for my network"
- "What are the usable IPs in each subnet?"

### 3. **validate_json**
Validate JSON syntax and structure for AWS configurations.

**Semantic keywords:** JSON, validate, IAM policy, CloudFormation, syntax, parse, check

**Example queries:**
- "Is this JSON valid?"
- "Check my IAM policy syntax"
- "Validate this CloudFormation template"

### 4. **generate_resource_name**
Generate standardized AWS resource names following best practices.

**Semantic keywords:** name, naming convention, S3, Lambda, DynamoDB, EC2, IAM, resource, best practice

**Example queries:**
- "What should I name my S3 bucket?"
- "Generate a name for my production Lambda function"
- "What are the naming rules for DynamoDB tables?"

## How Semantic Routing Works

Gateway uses tool descriptions as semantic search vectors:

1. **Tool Registration:** Each Lambda is registered with a rich description containing domain keywords
2. **Query Analysis:** When a query arrives, Gateway extracts semantic meaning
3. **Matching:** Gateway compares query semantics to tool descriptions
4. **Routing:** Best-matching tool is invoked automatically
5. **Validation:** Input schema ensures correct parameters

### Example Flow

```
User: "What service is this ARN for: arn:aws:s3:::my-bucket?"

Gateway analysis:
- Keywords detected: "service", "ARN"
- Semantic match: parse_arn (score: 0.95)
- Alternative matches: None above threshold

Routing decision:
→ Invoke parse_arn Lambda
→ Pass parameters: {"arn": "arn:aws:s3:::my-bucket"}

Result:
{
  "valid": true,
  "service": "s3",
  "resource": "my-bucket",
  "partition": "aws",
  ...
}
```

## Setup

### Prerequisites

- AWS CLI configured with appropriate credentials
- Python 3.12+
- Access to AWS Bedrock AgentCore (us-east-1)
- IAM permissions for Lambda, Bedrock, and IAM role creation

### Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Open the deployment notebook:
   ```bash
   jupyter notebook deploy_gateway.ipynb
   ```

3. Run all cells to:
   - Create IAM roles
   - Deploy Lambda functions
   - Create Gateway with SEMANTIC search
   - Register Lambda targets
   - Deploy agent
   - Test semantic routing

## Deployment Steps

The notebook walks through:

1. **IAM Role Creation**
   - Lambda execution role
   - AgentCore runtime role

2. **Lambda Deployment**
   - Package each tool as a zip file
   - Deploy to Lambda with Python 3.12 runtime
   - No external dependencies (uses stdlib only)

3. **Gateway Creation**
   - Create Gateway with `searchType="SEMANTIC"`
   - Protocol: MCP

4. **Target Registration**
   - Register each Lambda as a Gateway target
   - Provide semantic descriptions
   - Define input schemas for validation

5. **Agent Deployment**
   - Deploy agent connected to Gateway
   - Pass Gateway endpoint via environment variable
   - Agent automatically routes through Gateway

6. **Testing**
   - Run queries without tool names
   - Verify semantic routing works correctly
   - Check responses match expectations

## Testing Semantic Routing

The notebook includes test queries that demonstrate semantic matching:

| Query | Expected Tool | Why? |
|-------|--------------|------|
| "What service is this ARN for?" | `parse_arn` | Keywords: ARN, service |
| "Split my VPC into 4 subnets" | `calculate_subnet_cidr` | Keywords: VPC, subnets, split |
| "Is this JSON valid?" | `validate_json` | Keywords: JSON, valid |
| "What should I name my S3 bucket?" | `generate_resource_name` | Keywords: name, S3 bucket |

**Notice:** No tool names are mentioned in queries. Gateway routes based purely on semantic understanding.

## Key Differences from Traditional Agents

### Traditional Agent (Explicit Tools)
```python
# Agent must explicitly call tools by name
result = agent.call_tool("parse_arn", {"arn": "..."})
```

### Gateway Agent (Semantic Routing)
```python
# Agent asks in natural language
# Gateway handles routing automatically
result = agent.invoke("What service is this ARN for: ...?")
```

## Benefits of Semantic Routing

✅ **Natural interactions:** Users ask questions naturally without knowing tool names

✅ **Easier tool addition:** Just register with description - no agent code changes

✅ **Better discoverability:** Tools are found by semantic meaning, not exact naming

✅ **Reduced complexity:** Agent doesn't need tool-selection logic

✅ **Improved accuracy:** Gateway uses embeddings for better matching than keyword search

## Lambda Implementation Notes

All Lambda functions:
- Use Python 3.12 runtime
- Require no external dependencies (stdlib only)
- Implement real functionality (not mocks)
- Return structured JSON responses
- Handle errors gracefully

### Why Lambda for Tools?

- **No servers to manage:** Fully serverless
- **Same-account invocation:** Simple IAM-based calls
- **No networking needed:** Unlike private resources (Neo4j, etc.)
- **Full control:** Implement any logic in Python
- **Cost effective:** Pay only for invocations

## Troubleshooting

### Gateway not routing correctly

**Problem:** Queries go to wrong tool or fail to match

**Solutions:**
- Enhance tool descriptions with more semantic keywords
- Add examples in descriptions
- Check query phrasing - be specific
- Verify tools are registered with correct descriptions

### Lambda invocation errors

**Problem:** Lambda fails when invoked by Gateway

**Solutions:**
- Check Lambda execution role has required permissions
- Verify Lambda function exists and is active
- Test Lambda directly first (outside Gateway)
- Check CloudWatch Logs for error details

### Agent deployment fails

**Problem:** Agent deployment to AgentCore fails

**Solutions:**
- Verify IAM role trust policy allows bedrock.amazonaws.com
- Check region is us-east-1 (AgentCore availability)
- Ensure Gateway endpoint is correct
- Wait for IAM propagation (10+ seconds)

## Cleanup

To remove all resources, run the cleanup code in the notebook:

```python
# Delete agent
toolkit.delete_agent(agent_id)

# Delete Gateway targets
for target_id in target_ids.values():
    bedrock_client.delete_gateway_target(gatewayId=gateway_id, targetId=target_id)

# Delete Gateway
bedrock_client.delete_gateway(gatewayId=gateway_id)

# Delete Lambda functions
for tool_name in lambda_tools:
    function_name = f"agentcore-gateway-{tool_name.replace('_', '-')}"
    lambda_client.delete_function(FunctionName=function_name)

# Delete IAM roles
iam_client.detach_role_policy(
    RoleName=lambda_role_name,
    PolicyArn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
)
iam_client.delete_role(RoleName=lambda_role_name)
iam_client.delete_role(RoleName=agentcore_role_name)
```

## Next Steps

- **Add more tools:** Register additional Lambda functions with semantic descriptions
- **Improve descriptions:** Enhance semantic matching by refining tool descriptions
- **Test edge cases:** Try ambiguous queries to see how Gateway handles them
- **Integrate with memory:** Combine with Module 15 (AgentCore Memory) for stateful interactions
- **Monitor usage:** Check CloudWatch metrics for Gateway and Lambda invocations

## Resources

- [AWS Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html)
- [MCP (Model Context Protocol) Specification](https://spec.modelcontextprotocol.io/)
- [AWS Lambda Documentation](https://docs.aws.amazon.com/lambda/)
- [Strands Agents Framework](https://github.com/anthropics/strands-agents)

## Related Modules

- **Module 14:** AgentCore Basic Deployment - Deploy agent without Gateway
- **Module 15:** AgentCore with Memory - Add memory to agents
- **Module 3:** MCP Tools - Original MCP implementation without AgentCore
