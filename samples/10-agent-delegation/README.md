# Module 10: Agent Delegation

Hierarchical multi-agent systems - orchestrator agents delegate subtasks to specialized agents.

![Agent delegation flow showing orchestrator coordinating with specialist agents](images/agent-delegation-flow.svg)

---

## What You'll Learn

- **Agents as tools** - Pass agents directly in the tools list
- **Direct delegation** - Variable name becomes tool name, simplest setup
- **@tool wrapper** - Full control over invocation with pre/post processing
- **Model selection** - Use different models for orchestrator vs specialists
- **Independent context** - Each agent has its own conversation history
- **Silent execution** - Suppress specialist agent streaming output

---

## Files

| File | Purpose |
|------|---------|
| [simple_delegation.py](simple_delegation.py) | Direct delegation: researcher passed as tool to writer |
| [as_tool.py](as_tool.py) | @tool wrapper: custom research_assistant function wraps agent |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Simple delegation (agent passed directly)
python3 simple_delegation.py

# Advanced delegation (@tool wrapper with control)
python3 as_tool.py
```

**Try this:** "Write a summary of the latest Strands Agents SDK features"

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## The Problem

Single agents become too complex when they need expertise in multiple domains. A writer agent that also does web research needs:
- Writing tools + search tools
- System prompt covering writing AND research
- Context bloat from both writing and research work

**Solution:** Specialize. Build focused agents and compose them.

---

## Pattern: Direct Delegation (Simplest)

Pass an agent directly in the `tools` list. Variable name becomes the tool name.

**How it works:**
1. Create specialist agent with focused system prompt and tools
2. Pass specialist agent in orchestrator's tools list
3. Orchestrator calls specialist like any other tool
4. Specialist returns result as string

**Implementation:**

```python
from strands import Agent
from strands_tools import http_request

# Specialist: focused on research
researcher = Agent(
    name="research_specialist",
    system_prompt="You are a research specialist. Find factual information and cite sources.",
    tools=[http_request],
)

# Orchestrator: focused on writing
writer = Agent(
    system_prompt="You are a technical writer. Use the researcher to gather facts, then write a clear summary.",
    tools=[researcher],  # Agent passed directly as tool
)

writer("Write a summary of the latest Strands Agents SDK features.")
```

**What the orchestrator sees:**
- Tool name: `research_specialist` (from agent's `name` parameter)
- Tool description: agent's `system_prompt`
- Single `input` parameter (string)

**Trade-offs:**
- ✅ Simplest - minimal code
- ✅ Clean separation - each agent has focused role
- ✅ Independent context - specialist's history doesn't pollute orchestrator
- ❌ No control over invocation - orchestrator decides when to call
- ❌ Single string input/output only

**When to use:**
- Simple delegation where specialist just needs a query
- When you don't need pre/post processing
- Fast prototyping

---

## Pattern: @tool Wrapper (Full Control)

Wrap agent in a `@tool` function for custom input parameters, pre/post processing, and error handling.

**How it works:**
1. Define `@tool` decorated function
2. Create specialist agent inside the function (fresh context per call)
3. Add custom logic: multiple parameters, error handling, silent mode
4. Return processed result

**Implementation:**

```python
from strands import Agent, tool
from strands.models.bedrock import BedrockModel

# Different models for different roles
orchestrator_model = BedrockModel(model_id="us.anthropic.claude-sonnet-4-20250514-v1:0")
specialist_model = BedrockModel(model_id="us.anthropic.claude-haiku-4-20250514-v1:0")

@tool
def research_assistant(query: str, depth: str = "normal") -> str:
    """Research a topic and return sourced findings.
    
    Args:
        query: The research question
        depth: How thorough - "quick", "normal", or "deep"
    """
    try:
        # Create agent inside function - fresh context per call
        research_agent = Agent(
            model=specialist_model,  # Cheap model for specialist work
            system_prompt=f"You are a research specialist. Research depth: {depth}.",
            tools=[http_request],
            callback_handler=None,  # Suppress streaming output
        )
        response = research_agent(query)
        return str(response)  # Convert to string for orchestrator
    except Exception as e:
        return f"Research failed: {str(e)}"

# Orchestrator uses expensive model
writer = Agent(
    model=orchestrator_model,
    system_prompt="You are a technical writer. Use the research assistant to gather facts.",
    tools=[research_assistant],
)

result = writer("Write a summary of the latest Strands Agents SDK features.")
print(result)
```

**What the orchestrator sees:**
- Tool name: `research_assistant` (from function name)
- Tool description: function docstring
- Multiple parameters: `query` (required), `depth` (optional with default)

**Key features:**
- `callback_handler=None` - suppresses specialist's streaming output
- `str(response)` - convert agent response to string for orchestrator
- Fresh agent per call - no context pollution between calls
- Try/except - graceful error handling

**Trade-offs:**
- ✅ Full control - multiple parameters, pre/post processing
- ✅ Error handling - catch and report failures
- ✅ Silent execution - specialist output suppressed
- ✅ Cost optimization - use cheap model for specialists
- ❌ More code - requires wrapper function
- ❌ Fresh context - specialist doesn't remember previous calls

**When to use:**
- Multiple input parameters needed
- Pre/post processing required (validation, formatting, logging)
- Error handling important
- Silent specialist execution preferred
- Cost optimization (cheap specialist, expensive orchestrator)

---

## Comparison Table

| Feature | Direct Delegation | @tool Wrapper |
|---------|------------------|---------------|
| **Code complexity** | Minimal | Moderate |
| **Input parameters** | Single string | Multiple with types |
| **Output processing** | Direct passthrough | Custom formatting |
| **Error handling** | None | Try/except |
| **Specialist output** | Streams to console | Suppressed (silent) |
| **Context** | Persistent | Fresh per call |
| **Model selection** | Inherited | Custom per agent |
| **Best for** | Quick prototypes | Production use |

---

## Independent Context

Each agent maintains its own conversation history:

```python
# Orchestrator's conversation history
writer.messages  # User request, tool calls to researcher, final response

# Specialist's conversation history (if persistent)
researcher.messages  # Research queries it received
```

**With @tool wrapper:** Specialist agent created fresh per call - no history accumulates.

**With direct delegation:** Specialist agent persists - history accumulates across calls.

---

## Model Selection

Use expensive models for orchestration, cheap models for specialized work:

```python
# Orchestrator: expensive model (complex reasoning, planning)
orchestrator = Agent(
    model=BedrockModel(model_id="us.anthropic.claude-sonnet-4-20250514-v1:0"),
    tools=[specialist],
)

# Specialist: cheap model (focused task, less reasoning)
specialist = Agent(
    model=BedrockModel(model_id="us.anthropic.claude-haiku-4-20250514-v1:0"),
    tools=[http_request],
)
```

**Cost savings:** Orchestrator makes few LLM calls (planning), specialists do most of the work (cheap model).

---

## Silent vs Streaming

Control specialist output visibility:

```python
# Streaming (default) - user sees specialist output
specialist = Agent(tools=[http_request])

# Silent - user only sees orchestrator output
specialist = Agent(
    tools=[http_request],
    callback_handler=None,  # Suppress streaming
)
```

**Use silent mode when:**
- User only cares about final result
- Specialist output is intermediate/debugging info
- Cleaner UX (less noise)

---

## Multi-Specialist Systems

Orchestrator can delegate to multiple specialists:

```python
researcher = Agent(
    name="researcher",
    system_prompt="Find facts and cite sources.",
    tools=[http_request],
)

analyst = Agent(
    name="data_analyst",
    system_prompt="Analyze data and create visualizations.",
    tools=[calculator, python_repl],
)

writer = Agent(
    system_prompt="Coordinate research and analysis, then write final report.",
    tools=[researcher, analyst],
)
```

Orchestrator chooses which specialist(s) to call based on task.

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Specialist never called | Orchestrator doesn't understand when to use it | Improve orchestrator system prompt - describe when to delegate |
| Specialist output visible | Default streaming enabled | Set `callback_handler=None` on specialist |
| Specialist context bloat | Agent persists across calls | Use @tool wrapper to create fresh agent per call |
| High costs | Using expensive model for specialists | Use cheap model (Haiku) for specialists, expensive for orchestrator |
| Error in specialist | No error handling | Wrap specialist call in try/except (use @tool wrapper) |

---

## Best Practices

1. **Keep specialists focused** - one domain per specialist (research, analysis, formatting)
2. **Name specialists clearly** - `name=` parameter or function name describes its role
3. **Write clear system prompts** - specialist knows its job, orchestrator knows when to delegate
4. **Use cheap models for specialists** - orchestrator needs reasoning, specialists just execute
5. **Silent execution in production** - suppress specialist output unless debugging

---

## Next Steps

Continue to [Module 11: Graph Workflows](../11-graph-workflows/README.md) to learn how to build deterministic multi-agent workflows with guaranteed execution order.

---

## Resources

- [Strands Multi-Agent Documentation](https://strandsagents.com/latest/multi-agent/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Agent as Tool API Reference](https://strandsagents.com/latest/api/agents-as-tools/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**When should I use direct delegation vs @tool wrapper?**

Use direct delegation for quick prototypes or simple cases where the specialist just needs a query string. Use @tool wrapper for production when you need: (1) multiple input parameters, (2) error handling, (3) silent execution, (4) pre/post processing, or (5) per-call fresh context. The @tool wrapper gives you full control at the cost of more code.

**Does the specialist agent remember previous calls?**

With direct delegation: yes, the specialist agent persists and accumulates history across calls. With @tool wrapper (agent created inside function): no, fresh context per call. Choose based on whether you want the specialist to remember context or start clean each time.

**Can I use different model providers for orchestrator vs specialist?**

Yes. The orchestrator and specialist are independent agents - they can use different models, providers, and configurations. Example: orchestrator on Bedrock Sonnet, specialist on OpenAI GPT-4, or orchestrator on Anthropic Claude, specialist on Ollama local model. Mix and match as needed.

**How do I control which specialist the orchestrator calls?**

The orchestrator's LLM decides based on: (1) tool name, (2) tool description (system prompt or docstring), and (3) orchestrator's system prompt. Make these clear and distinct. Example: name `researcher` with description "Find factual information" vs `data_analyst` with description "Analyze numbers and create charts". The orchestrator learns from these descriptions.

**What happens if the specialist call fails?**

With direct delegation: error bubbles up to orchestrator as tool error. With @tool wrapper: catch exceptions and return error message as string - orchestrator sees it as normal tool result and can retry or adjust. The @tool wrapper approach gives you more control over error handling and retry logic.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
