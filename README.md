# Build AI Agents with Strands SDK: From 3-Line Loops to Multi-Agent Swarms

Learn AI agent development from fundamentals to advanced orchestration with Strands Agents SDK — a model-agnostic Python framework supporting Amazon Bedrock, OpenAI, Anthropic, and Ollama.

**13 hands-on modules with runnable code** covering agent loops, MCP tool integration, lifecycle hooks, steering handlers, and multi-agent patterns (delegation, graphs, swarms).

---

## What You'll Learn

Build production-ready AI agents progressively:

- **Agent fundamentals:** 3-line agents, tool integration, message inspection
- **Model flexibility:** Swap between Bedrock, OpenAI, Anthropic, Ollama without code changes
- **Tool ecosystem:** Connect to MCP (Model Context Protocol) servers for external APIs
- **Production patterns:** Hooks, steering handlers, conversation management, session persistence
- **Multi-agent systems:** Delegation, deterministic graphs, autonomous swarms
- **Quality assurance:** LLM-as-judge, trajectory evaluation, custom evaluators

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

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other providers.

---

## Modules

| # | Topic | Python Scripts | Notebook |
|---|-------|----------------|----------|
| **1** | Agent Loop | [simple_agent.py](samples/01-agent-loop/simple_agent.py), [agent_with_tools.py](samples/01-agent-loop/agent_with_tools.py) | [module-01.ipynb](samples/01-agent-loop/module-01-agent-loop.ipynb) |
| **2** | Model Providers | [model_providers.py](samples/02-model-providers/model_providers.py) | [module-02.ipynb](samples/02-model-providers/module-02-model-providers.ipynb) |
| **3** | MCP Tools | [mcp_http.py](samples/03-mcp-tools/mcp_http.py), [tool_executor.py](samples/03-mcp-tools/tool_executor.py) | [module-03.ipynb](samples/03-mcp-tools/module-03.ipynb) |
| **4** | Callbacks & Streaming | [callbacks_streaming.py](samples/04-callbacks-streaming/callbacks_streaming.py), [fastapi_streaming.py](samples/04-callbacks-streaming/fastapi_streaming.py) | [module-04.ipynb](samples/04-callbacks-streaming/module-04.ipynb) |
| **5** | Lifecycle Hooks | [approval_interrupt.py](samples/05-lifecycle-hooks/approval_interrupt.py), [rate_limiter.py](samples/05-lifecycle-hooks/rate_limiter.py) | [module-05.ipynb](samples/05-lifecycle-hooks/module-05.ipynb) |
| **6** | Plugins & Skills | [customer_service.py](samples/06-plugins-skills/customer_service.py) | [module-06.ipynb](samples/06-plugins-skills/module-06.ipynb) |
| **7** | Steering Handlers | [customer_service_steering.py](samples/07-steering-handlers/customer_service_steering.py), [steering_handlers.py](samples/07-steering-handlers/steering_handlers.py) | [module-07.ipynb](samples/07-steering-handlers/module-07.ipynb) |
| **8** | Conversation Management | [sliding_window_simple.py](samples/08-conversation-mgmt/sliding_window_simple.py), [summarizing_simple.py](samples/08-conversation-mgmt/summarizing_simple.py) | [module-08.ipynb](samples/08-conversation-mgmt/module-08.ipynb) |
| **9** | Session Managers | [file_session_simple.py](samples/09-session-managers/file_session_simple.py), [s3_session.py](samples/09-session-managers/s3_session.py) | [module-09.ipynb](samples/09-session-managers/module-09.ipynb) |
| **10** | Agent Delegation | [simple_delegation.py](samples/10-agent-delegation/simple_delegation.py), [as_tool.py](samples/10-agent-delegation/as_tool.py) | [module-10.ipynb](samples/10-agent-delegation/module-10.ipynb) |
| **11** | Graph Workflows | [basic_graph.py](samples/11-graph-workflows/basic_graph.py) | [module-11.ipynb](samples/11-graph-workflows/module-11.ipynb) |
| **12** | Agent Swarms | [debugging_swarm.py](samples/12-agent-swarms/debugging_swarm.py) | [module-12.ipynb](samples/12-agent-swarms/module-12.ipynb) |
| **13** | Evaluations | [basic_eval.py](samples/13-evaluations/basic_eval.py), [trajectory_eval.py](samples/13-evaluations/trajectory_eval.py), [custom_evaluator.py](samples/13-evaluations/custom_evaluator.py) | [module-13.ipynb](samples/13-evaluations/module-13.ipynb) |

---

## How to Use This Course

### Option 1: Run Python Scripts
Each module folder contains standalone Python examples:

```bash
cd samples/01-agent-loop
python3 simple_agent.py
```

### Option 2: Interactive Notebooks
Open notebooks in JupyterLab or VS Code with the Jupyter extension. Each notebook includes:
- Module overview and learning objectives
- Runnable code with explanations
- Hands-on challenges
- Key takeaways

```bash
pip install jupyter
cd samples/01-agent-loop
# Open module-01-agent-loop.ipynb in JupyterLab or VS Code
```

---

## Model Provider Setup

Strands works with any model provider. Choose one:

### Amazon Bedrock (default)

1. [Create AWS account](https://aws.amazon.com/free/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) (free tier works)
2. [Enable model access in Bedrock console](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
3. Configure credentials:

```bash
aws configure
# OR
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2
```

### Anthropic Direct API

```bash
pip install "strands-agents[anthropic]"
export ANTHROPIC_API_KEY=your_key
```

### OpenAI

```bash
pip install "strands-agents[openai]"
export OPENAI_API_KEY=your_key
```

### Ollama (local, no API key)

```bash
pip install "strands-agents[ollama]"
brew install ollama        # macOS
ollama serve
ollama pull llama3.1
```

---

## Key Concepts

### What is Strands Agents SDK?

Open-source Python framework for building AI agents with a **model-driven approach**. The agent (LLM) decides when to use tools and how to respond — you provide tools and guardrails, not hardcoded logic.

**Key differentiators:**
- Model-agnostic: same code works with Bedrock, OpenAI, Anthropic, Ollama
- MCP native: integrates with Model Context Protocol for standardized tool servers
- Production-ready: hooks, steering, session management, evaluations built-in

[Strands documentation](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) | [GitHub](https://github.com/strands-agents/sdk-python)

### What is MCP (Model Context Protocol)?

Standardized protocol for connecting AI agents to external tools and data sources. MCP servers expose tools over HTTP or stdio; agents discover and invoke them automatically.

[MCP specification](https://modelcontextprotocol.io)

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

# Module 13: Evaluations
pip install strands-agents-evals
```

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

Yes. Strands is model-agnostic. Swap `BedrockModel` for `OpenAIModel`, `AnthropicModel`, or `OllamaModel` — your agent code stays identical.

### Do I need AWS to use this course?

No. AWS Bedrock is the default provider, but you can use Anthropic, OpenAI, or Ollama (local, free). See Model Provider Setup above.

### What's the difference between steering handlers and hooks?

- **Hooks** (Module 5): Run before/after tool calls. Example: require approval before executing.
- **Steering handlers** (Module 7): Inspect and modify agent behavior. Example: enforce "lookup customer → check order → process refund" workflow.

### How do I choose between graphs and swarms?

- **Graphs** (Module 11): Use when you know the execution order upfront. Example: always research → analyze → write.
- **Swarms** (Module 12): Use when agents should decide next steps dynamically. Example: debugging where log analysis might reveal the issue, or metrics might.

### Can I use this code in production?

Yes, but test thoroughly. This course teaches patterns used in production systems at Amazon and other companies. Add error handling, monitoring, and load testing before production deployment.

---

## References

- [Strands Agents Documentation](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Strands Agents GitHub](https://github.com/strands-agents/sdk-python)
- [Model Context Protocol Specification](https://modelcontextprotocol.io)
- [Agent Skills Specification](https://agentskills.io)
- [Amazon Bedrock Documentation](https://docs.aws.amazon.com/bedrock/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](LICENSE) file for details.
