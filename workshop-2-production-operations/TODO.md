# Workshop 2 — Remaining TODOs

## 1. Gateway/Memory ID Propagation
- The AgentCore CLI injects `BEDROCK_AGENTCORE_MEMORY_ID` into the runtime environment automatically when memory is configured in `agentcore.json`
- For Gateway endpoint URL: use `agentcore fetch` after deploy to get the endpoint, or read it from CDK outputs
- **Action:** Update Module 2 (`connect_gateway.py`) and Module 3 (`agent_with_memory.py`) to read from environment variables:
  ```python
  GATEWAY_ENDPOINT_URL = os.environ.get("AGENTCORE_GATEWAY_URL", "YOUR_GATEWAY_ENDPOINT_URL")
  MEMORY_ID = os.environ.get("BEDROCK_AGENTCORE_MEMORY_ID", "YOUR_MEMORY_ID")
  ```
- Add a step in Module 1 notebook: "After deploy, run `agentcore fetch` and note the Gateway URL"
- Add a step in Module 3 notebook: "After `agentcore add memory && agentcore deploy`, the memory ID is injected automatically"

## 2. IAM Permissions
- **Action:** Create a `iam-policy.json` at the workshop root with minimum permissions needed:
  - `bedrock:InvokeModel`, `bedrock:InvokeModelWithResponseStream`
  - `bedrock-agentcore:*` (for Runtime, Memory, Gateway, Harness)
  - `lambda:CreateFunction`, `lambda:InvokeFunction`
  - `iam:CreateRole`, `iam:PassRole`
  - `cloudformation:*` (for CDK)
  - `s3:*` (for CDK assets)
  - `logs:*` (for observability)
- For hosted workshop environments, this should be pre-configured in the participant's role

## 3. CDK Bootstrap
- **Action:** Add to Module 1 notebook before the deploy step:
  ```
  # One-time setup (skip if already done)
  # !cdk bootstrap aws://ACCOUNT_ID/us-east-1
  ```
- For hosted workshops, CDK should be pre-bootstrapped in the account

## 4. Managed Harness API (Module 5)
- The CLI approach is confirmed correct:
  ```bash
  npm install -g @aws/agentcore@preview  # Preview channel required
  agentcore create --name myagent --model-provider bedrock
  agentcore deploy
  agentcore invoke --harness myagent --session-id "$(uuidgen)" "Hello"
  ```
- For tools, the harness supports Gateway ARN references:
  ```json
  {"gateway": {"gatewayArn": "arn:aws:bedrock-agentcore:..."}}
  ```
- **Action:** Verify Module 5 notebook uses `agentcore` CLI commands (not raw boto3 `create-harness`) since that's the recommended path
- Note: Managed harness requires `@aws/agentcore@preview` — different from the stable CLI used in Workshop 1

## 5. Cleanup Instructions
- **Action:** Add a `CLEANUP.md` at workshop root and a final cell in the last notebook of each workshop:

### Workshop 1 Cleanup:
```bash
# Delete the AgentCore Runtime
agentcore remove all
agentcore deploy

# Or delete the CloudFormation stack directly
aws cloudformation delete-stack --stack-name AgentCore-<project-name>-default --region us-east-1
```

### Workshop 2 Cleanup:
```bash
# Delete Lambda tools stack
cd workshop-2-production-operations/01-gateway-lambda-tools/cdk
cdk destroy

# Delete Gateway (if created separately)
aws bedrock-agentcore-control delete-gateway --gateway-id YOUR_GATEWAY_ID --region us-east-1

# Delete Memory
aws bedrock-agentcore-control delete-memory --memory-id YOUR_MEMORY_ID --region us-east-1

# Delete Harness
aws bedrock-agentcore-control delete-harness --harness-id YOUR_HARNESS_ID --region us-east-1

# Delete AgentCore Runtime (from Workshop 1)
agentcore remove all && agentcore deploy
```

## 6. Timing Validation
- Run through each module with a timer before the actual workshop
- Have pre-built "skip ahead" checkpoints if a module runs long
