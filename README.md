# Build Production AI Agents: From 3-Line Loops to Amazon Bedrock AgentCore

Learn AI agent development from fundamentals to production deployment with [Strands Agents SDK](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) — a model-agnostic Python framework supporting [Amazon Bedrock](https://aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el), [OpenAI](https://openai.com), [Anthropic](https://anthropic.com), and [Ollama](https://ollama.com). This workshop demonstrates patterns that work across LangGraph, AutoGen, and other agent frameworks.

**16 hands-on modules** covering agent loops, [MCP (Model Context Protocol)](https://modelcontextprotocol.io) tool integration, lifecycle hooks, steering handlers, multi-agent patterns (delegation, graphs, swarms), and production deployment with [Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el).

---

## What You'll Learn

Build production-ready AI agents progressively:

- **Agent fundamentals:** 3-line agents, tool integration, message inspection
- **Model flexibility:** Swap between Bedrock, OpenAI, Anthropic, Ollama without code changes
- **Tool ecosystem:** Connect to MCP (Model Context Protocol) servers for external APIs
- **Production patterns:** Hooks, steering handlers, conversation management, session persistence
- **Multi-agent systems:** Delegation, deterministic graphs, autonomous swarms
- **Quality assurance:** LLM-as-judge, trajectory evaluation, custom evaluators
- **Production deployment:** Amazon Bedrock AgentCore with memory, semantic routing, and Gateway integration

---

## Quick Start

```bash
# Clone and install
git clone https://github.com/morganwillisaws/strands-course.git
cd strands-course
python3 -m venv .venv && source .venv/bin/activate
pip install strands-agents strands-agents-tools

# Run first example
cd samples/01-agent-loop
python3 simple_agent.py
```

**Prerequisites:** 
- Python 3.10+ 
- [AWS credentials](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-quickstart.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) (for Bedrock) OR API keys for [OpenAI](https://platform.openai.com/api-keys) / [Anthropic](https://console.anthropic.com/)
- [Jupyter](https://jupyter.org/install) or [VS Code](https://code.visualstudio.com/) with Jupyter extension (for notebooks)

---

## Modules

| # | Topic | Description | Notebook |
|---|-------|-------------|----------|
| **1** | [Agent Loop](samples/01-agent-loop/) | 3-line agents, tool integration, message inspection | [module-01.ipynb](samples/01-agent-loop/module-01-agent-loop.ipynb) |
| **2** | [Model Providers](samples/02-model-providers/) | Swap between Bedrock, OpenAI, Anthropic, Ollama | [module-02.ipynb](samples/02-model-providers/module-02-model-providers.ipynb) |
| **3** | [MCP Tools](samples/03-mcp-tools/) | Connect to Model Context Protocol servers | [module-03.ipynb](samples/03-mcp-tools/module-03.ipynb) |
| **4** | [Callbacks & Streaming](samples/04-callbacks-streaming/) | Real-time streaming, FastAPI integration | [module-04.ipynb](samples/04-callbacks-streaming/module-04.ipynb) |
| **5** | [Lifecycle Hooks](samples/05-lifecycle-hooks/) | Pre/post tool execution hooks, approvals, rate limiting | [module-05.ipynb](samples/05-lifecycle-hooks/module-05.ipynb) |
| **6** | [Plugins & Skills](samples/06-plugins-skills/) | Reusable agent skills and plugin system | [module-06.ipynb](samples/06-plugins-skills/module-06.ipynb) |
| **7** | [Steering Handlers](samples/07-steering-handlers/) | Enforce workflows, modify agent behavior | [module-07.ipynb](samples/07-steering-handlers/module-07.ipynb) |
| **8** | [Conversation Management](samples/08-conversation-mgmt/) | Sliding window, summarization for long conversations | [module-08.ipynb](samples/08-conversation-mgmt/module-08.ipynb) |
| **9** | [Session Managers](samples/09-session-managers/) | File and S3-based session persistence | [module-09.ipynb](samples/09-session-managers/module-09.ipynb) |
| **10** | [Agent Delegation](samples/10-agent-delegation/) | Hand off to specialist agents | [module-10.ipynb](samples/10-agent-delegation/module-10.ipynb) |
| **11** | [Graph Workflows](samples/11-graph-workflows/) | Deterministic multi-agent graphs | [module-11.ipynb](samples/11-graph-workflows/module-11.ipynb) |
| **12** | [Agent Swarms](samples/12-agent-swarms/) | Autonomous swarms for dynamic problem-solving | [module-12.ipynb](samples/12-agent-swarms/module-12.ipynb) |
| **13** | [Evaluations](samples/13-evaluations/) | LLM-as-judge, trajectory evaluation, custom metrics | [module-13.ipynb](samples/13-evaluations/module-13.ipynb) |
| **14** | [AgentCore Basic](samples/14-agentcore-basic/) | Deploy agents to Amazon Bedrock AgentCore Runtime | [deploy_agent.ipynb](samples/14-agentcore-basic/deploy_agent.ipynb) |
| **15** | [AgentCore Memory](samples/15-agentcore-memory/) | Add persistent memory to production agents | [deploy_agent_memory.ipynb](samples/15-agentcore-memory/deploy_agent_memory.ipynb) |
| **16** | [AgentCore Gateway](samples/16-agentcore-gateway/) | Semantic routing with Lambda tools via Gateway | [deploy_gateway.ipynb](samples/16-agentcore-gateway/deploy_gateway.ipynb) |

---

## How to Use This Course

### Option 1: Run Python Scripts
Each module folder contains standalone Python examples:

```bash
cd samples/01-agent-loop
python3 simple_agent.py
```

### Option 2: Interactive Notebooks
Each module includes a Jupyter notebook with explanations, runnable code, and hands-on challenges.

**To use the notebooks:**
1. Install Jupyter: `pip install jupyter`
2. Navigate to a module directory: `cd samples/01-agent-loop`
3. Open `module-01-agent-loop.ipynb` in [JupyterLab](https://jupyter.org/) or [VS Code with Jupyter extension](https://code.visualstudio.com/docs/datascience/jupyter-notebooks)

---

## Model Provider Setup

Strands works with any model provider. Choose one:

### Amazon Bedrock (default, recommended)

[Amazon Bedrock](https://aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) is a fully managed service that offers foundation models from leading AI companies through a single API.

1. [Create AWS account](https://aws.amazon.com/free/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) (free tier works)
2. [Enable model access in Bedrock console](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
3. [Configure AWS credentials](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-quickstart.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el):

```bash
aws configure
# OR
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2
```

### Anthropic Direct API

[Anthropic API](https://docs.anthropic.com/en/api/getting-started) provides direct access to Claude models.

```bash
pip install "strands-agents[anthropic]"
export ANTHROPIC_API_KEY=your_key
```

Get your API key: [Anthropic Console](https://console.anthropic.com/)

### OpenAI

[OpenAI API](https://platform.openai.com/docs/api-reference) provides access to GPT models.

```bash
pip install "strands-agents[openai]"
export OPENAI_API_KEY=your_key
```

Get your API key: [OpenAI Platform](https://platform.openai.com/api-keys)

### Ollama (local, no API key)

[Ollama](https://ollama.com/) runs models locally without external API calls.

```bash
pip install "strands-agents[ollama]"
brew install ollama        # macOS
ollama serve
ollama pull llama3.1
```

[Ollama installation guide](https://github.com/ollama/ollama#quickstart)

---

## Key Concepts

### What is Strands Agents SDK?

[Strands Agents SDK](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) is an open-source Python framework for building AI agents with a **model-driven approach**. The agent (LLM) decides when to use tools and how to respond — you provide tools and guardrails, not hardcoded logic.

**Key differentiators:**
- **Model-agnostic:** Same code works with Amazon Bedrock, OpenAI, Anthropic, Ollama
- **MCP native:** Integrates with [Model Context Protocol](https://modelcontextprotocol.io) for standardized tool servers
- **Production-ready:** Hooks, steering, session management, evaluations built-in

**Resources:**
- [Strands Documentation](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Strands GitHub Repository](https://github.com/strands-agents/sdk-python)
- [PyPI Package](https://pypi.org/project/strands-agents/)

### What is MCP (Model Context Protocol)?

[Model Context Protocol (MCP)](https://modelcontextprotocol.io) is a standardized protocol for connecting AI agents to external tools and data sources. MCP servers expose tools over HTTP or stdio; agents discover and invoke them automatically.

**Resources:**
- [MCP Specification](https://modelcontextprotocol.io)
- [MCP GitHub](https://github.com/modelcontextprotocol)
- [AWS Knowledge MCP Server](https://knowledge-mcp.global.api.aws) (used in Module 3)

### What is Amazon Bedrock AgentCore?

[Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) is a fully managed platform for deploying AI agents to production with zero infrastructure management, auto-scaling, built-in observability, and enterprise authentication.

**Resources:**
- [AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [AgentCore Starter Toolkit](https://pypi.org/project/bedrock-agentcore-starter-toolkit/)
- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

### When to Use Each Multi-Agent Pattern?

| Pattern | When to Use | Example |
|---------|-------------|---------|
| **Delegation** (Module 10) | One agent hands off to specialists | Research agent → Writer agent |
| **Graphs** (Module 11) | Known execution order, parallel steps | Research → Analysis + Summary → Report |
| **Swarms** (Module 12) | Unknown order, agents decide dynamically | Incident debugging with triage, logs, metrics agents |

---

## Additional Dependencies

Some modules require extra packages:

```bash
# Module 4: FastAPI streaming
pip install fastapi uvicorn

# Module 9: S3 session management
pip install boto3

# Module 13: Evaluations
pip install strands-agents-evals

# Modules 14-16: AgentCore deployment
pip install boto3 bedrock-agentcore-starter-toolkit
```

**Service links:**
- [FastAPI](https://fastapi.tiangolo.com/) — Modern web framework for building APIs
- [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html) — AWS SDK for Python
- [Amazon S3](https://aws.amazon.com/s3/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) — Object storage service
- [Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) — Managed agent deployment platform

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'strands'` | `pip install strands-agents` |
| `No AWS credentials found` | Run `aws configure` or set environment variables |
| `ModuleNotFoundError: No module named 'strands_tools'` | `pip install strands-agents-tools` |
| `424 Timeout` on MCP tools | Tool took >7s. Use async patterns (Module 3) |
| Import error for `skills` folder | Run from the module directory: `cd samples/video-XX-name` |

---

## FAQ

### Can I use this with models other than Claude?

Yes. Strands is model-agnostic. Swap `BedrockModel` for `OpenAIModel`, `AnthropicModel`, or `OllamaModel` — your agent code stays identical. Module 2 demonstrates all providers.

### Do I need AWS to use this course?

No. Amazon Bedrock is the default provider, but you can use [Anthropic API](https://console.anthropic.com/), [OpenAI API](https://platform.openai.com/api-keys), or [Ollama](https://ollama.com/) (local, free). See Model Provider Setup above. Modules 14-16 (AgentCore deployment) require an AWS account.

### What's the difference between steering handlers and hooks?

- **Hooks** (Module 5): Run before/after tool calls. Example: require approval before executing, rate limiting.
- **Steering handlers** (Module 7): Inspect and modify agent behavior. Example: enforce "lookup customer → check order → process refund" workflow.

Both are described in the [Strands documentation](https://strandsagents.com/latest/user-guide/hooks/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el).

### How do I choose between graphs and swarms?

- **Graphs** (Module 11): Use when you know the execution order upfront. Example: always research → analyze → write. Deterministic and predictable.
- **Swarms** (Module 12): Use when agents should decide next steps dynamically. Example: debugging where log analysis might reveal the issue, or metrics might. Autonomous and adaptive.

See the [multi-agent patterns comparison](https://strandsagents.com/latest/user-guide/multi-agent/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el).

### Can I use this code in production?

Yes, but test thoroughly. This course teaches patterns used in production systems. Modules 14-16 demonstrate production deployment to [Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Add error handling, monitoring, and load testing before production use.

### How do I deploy agents to production?

Modules 14-16 cover production deployment:
- **Module 14:** Deploy to Amazon Bedrock AgentCore Runtime
- **Module 15:** Add persistent memory across sessions
- **Module 16:** Semantic routing with Lambda tools via Gateway

For containerized deployment, see the [Strands deployment guide](https://strandsagents.com/latest/user-guide/deploy/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el).

---

## Services & Tools Used

This workshop uses the following services and tools:

### Core Framework
- **[Strands Agents SDK](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Model-agnostic Python framework for building AI agents
- **[PyPI: strands-agents](https://pypi.org/project/strands-agents/)** — Main package
- **[PyPI: strands-agents-tools](https://pypi.org/project/strands-agents-tools/)** — Prebuilt tools (HTTP, time, calculators)
- **[PyPI: strands-agents-evals](https://pypi.org/project/strands-agents-evals/)** — Evaluation framework (Module 13)

### Model Providers
- **[Amazon Bedrock](https://aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Fully managed service for foundation models (default)
- **[Anthropic API](https://docs.anthropic.com/en/api/getting-started)** — Direct Claude API access
- **[OpenAI API](https://platform.openai.com/docs/api-reference)** — GPT models
- **[Ollama](https://ollama.com/)** — Local model execution

### AWS Services (Modules 14-16)
- **[Amazon Bedrock AgentCore](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Managed agent deployment platform
- **[Amazon Bedrock AgentCore Gateway](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore-gateway.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Semantic routing for tools (Module 16)
- **[AWS Lambda](https://aws.amazon.com/lambda/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Serverless compute for tools (Module 16)
- **[Amazon S3](https://aws.amazon.com/s3/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Object storage for sessions (Module 9)
- **[Amazon ECR](https://aws.amazon.com/ecr/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Container registry for agent images
- **[AWS IAM](https://aws.amazon.com/iam/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)** — Identity and access management

### Protocols & Standards
- **[Model Context Protocol (MCP)](https://modelcontextprotocol.io)** — Standardized tool integration (Module 3)
- **[Agent Skills Specification](https://agentskills.io)** — Skill definition standard (Module 6)
- **[OpenTelemetry](https://opentelemetry.io/)** — Observability for production agents

### Development Tools
- **[FastAPI](https://fastapi.tiangolo.com/)** — Web framework for streaming (Module 4)
- **[boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)** — AWS SDK for Python
- **[Jupyter](https://jupyter.org/)** — Interactive notebooks
- **[VS Code](https://code.visualstudio.com/)** — IDE with Jupyter extension

---

## References

- [Strands Agents Documentation](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Strands Agents GitHub](https://github.com/strands-agents/sdk-python)
- [Model Context Protocol Specification](https://modelcontextprotocol.io)
- [Agent Skills Specification](https://agentskills.io)
- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Amazon Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/latest/userguide/agents-agentcore.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](LICENSE) file for details.
