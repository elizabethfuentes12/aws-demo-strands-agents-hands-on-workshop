# Module 7: Deploy to AgentCore Runtime

Package the customer service agent as a service and deploy it to **Bedrock AgentCore Runtime**, then invoke it from the CLI.

> AgentCore (Amazon Bedrock AgentCore) is a managed runtime for hosting agents. See the [AgentCore docs](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el).

## What you'll build

A deployable agent wrapped in `BedrockAgentCoreApp` with an `@app.entrypoint`, deployed with the [AgentCore CLI](https://github.com/aws/agentcore-cli) (`@aws/agentcore`, generally available) and invoked with `agentcore invoke`.

## Architecture

![AgentCore deployment architecture](./images/agentcore-basic-architecture.png)

`agentcore deploy` installs the ARM64 dependencies, zips your agent code (a CodeZip runtime, no container), and deploys the AgentCore Runtime and its IAM execution role with AWS CloudFormation through CDK. At invocation, the execution role grants the runtime access to Amazon Bedrock for inference, the agent runs its tools, and Amazon CloudWatch captures logs and traces — all with no servers to manage.

## Files

| File | Purpose |
|------|---------|
| `module-07-deploy.ipynb` | Walkthrough: create, deploy, invoke, and clean up |
| `main.py` | Deployable entrypoint (`BedrockAgentCoreApp` + agent) |
| `pyproject.toml` | Runtime dependencies the AgentCore CLI packages (CodeZip reads only this file) |
| `steering_handlers.py` | Steering handlers from Module 3 |
| `skills/` | Workflow skills from Module 3 |
| `customer_service_tools.py` | Mock tools (shared across modules) |
| `requirements.txt` | Same pins, for running the notebook locally |

## What do I need before I start?

- AWS credentials with AgentCore access and Amazon Bedrock model access (the agent uses the Strands default model)
- Node.js 20.12 or later and [uv](https://docs.astral.sh/uv/getting-started/installation/)
- The AgentCore CLI. If you installed the deprecated `bedrock-agentcore-starter-toolkit`, uninstall it first: both install an `agentcore` command.

```bash
pip uninstall -y bedrock-agentcore-starter-toolkit
npm install -g @aws/agentcore@1.7.0
agentcore --version
```

## How do I deploy it?

Open `module-07-deploy.ipynb` in **VS Code** or **JupyterLab** for the full walkthrough, then run from this folder:

```bash
agentcore create --name CustomerService --skip-git          # new AgentCore project in ./CustomerService
cd CustomerService
agentcore add runtime --name CustomerServiceAgent --language python
cp ../main.py ../customer_service_tools.py ../steering_handlers.py ../pyproject.toml app/CustomerServiceAgent/
agentcore deploy                                             # zip the code and deploy the runtime with CloudFormation
agentcore invoke --runtime CustomerServiceAgent --payload '{"prompt": "I am customer C-1001. What are my recent orders?"}'
```

The CodeZip build runs without Docker. The first deploy bootstraps CDK in your account and takes a few minutes. Use `agentcore status` to see what is deployed and `agentcore logs runtime --since 5m` to read the runtime logs.

## Test locally first

`main.py` runs standalone (it calls `app.run()`), so you can verify the agent before deploying. From this folder:

```bash
pip install -r requirements.txt
python main.py
```

From the `CustomerService` folder, `agentcore dev` runs the runtime locally too. The agent uses `context_manager="auto"`, which also gives it a `retrieve_context` tool to read back content it moved out of context.

## How do I delete everything?

The runtime bills while it is invoked. From the `CustomerService` folder, remove every resource from the project and deploy the empty project. The CLI then deletes the CloudFormation stack, which removes the runtime and its IAM role:

```bash
agentcore remove all --yes
agentcore deploy --yes
```

Two things stay after teardown:

- The runtime log group, which the runtime creates on its own (CloudWatch Logs charges for stored logs). Find it and delete it:

  ```bash
  aws logs describe-log-groups --log-group-name-prefix /aws/bedrock-agentcore/runtimes/ --query 'logGroups[].logGroupName'
  aws logs delete-log-group --log-group-name /aws/bedrock-agentcore/runtimes/<runtime-id>-DEFAULT
  ```

- The code zip in the CDK bootstrap (`CDKToolkit`) assets bucket. The bootstrap stack stays in your account because other CDK apps use it.

## What's next

This completes Workshop 1. **[Workshop 2](../../workshop-2-production-operations/)** takes the agent to production with managed Gateway tools, memory, and observability.
