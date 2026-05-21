# Module 1: The Agent Loop

Understanding how AI agents process requests and generate responses through an iterative loop pattern.

![AI agent loop flow showing user input through LLM processing to response generation](images/agent-loop-flow.svg)

---

## What You'll Learn

- **Agent loop fundamentals** - How agents receive input, process with LLM, and generate responses
- **Tool integration** - Extending agents with custom functions
- **Message inspection** - Understanding conversation history
- **Metrics tracking** - Monitoring token usage and latency

---

## Files

| File | Purpose |
|------|---------|
| [simple_agent.py](simple_agent.py) | Minimal 3-line agent implementation |
| [agent_with_tools.py](agent_with_tools.py) | Agent with custom tools, system prompt, message history |
| [module-01-agent-loop.ipynb](module-01-agent-loop.ipynb) | Interactive Jupyter notebook with explanations and challenges |

---

## Quick Start

```bash
# Run the simplest agent
python3 simple_agent.py

# Run agent with tools
python3 agent_with_tools.py
```

**Prerequisites:** Python 3.10+, AWS credentials configured (for Bedrock) OR API keys for other model providers.

---

## How the Agent Loop Works

1. **User Input** → User sends a message to the agent
2. **Agent Receives** → Agent processes the incoming request
3. **LLM Processes** → Large language model analyzes and decides next action
4. **Tool Execution** (optional) → Agent calls tools if needed
5. **Response Generated** → Agent creates final answer
6. **User Output** → Response delivered back to user

The agent repeats steps 3-4 until it has enough information to generate a complete response.

---

## Example: 3-Line Agent

```python
from strands import Agent

agent = Agent()
agent("What is the capital of France?")
```

This minimal example creates a working conversational agent. The agent loop handles everything: receiving input, calling the LLM, and returning the response.

---

## Example: Agent with Tools

```python
from strands import Agent, tool
from strands_tools import http_request, current_time

@tool
def letter_counter(word: str, letter: str) -> int:
    """Count occurrences of a specific letter in a word."""
    return word.lower().count(letter.lower())

SYSTEM_PROMPT = """You are a personal assistant. 
Be professional, warm, and helpful."""

agent = Agent(
    tools=[http_request, current_time, letter_counter],
    system_prompt=SYSTEM_PROMPT
)

result = agent("How many stars does the strands-agents repo have, what time is it, and how many R's in strawberry?")
```

The agent autonomously decides which tools to use and in what order.

---

## Inspecting Agent Behavior

### View Message History

```python
import json
print(json.dumps(agent.messages, indent=2))
```

Shows the complete conversation including:
- System prompt
- User messages
- Assistant responses
- Tool calls and results

### View Metrics

```python
print(result.metrics.get_summary())
print(f"Total cycles: {result.metrics.get_summary()['total_cycles']}")
print(f"Total tokens: {result.metrics.accumulated_usage['totalTokens']}")
print(f"Duration: {sum(result.metrics.cycle_durations):.2f}s")
```

Metrics help you:
- Estimate API costs
- Optimize prompt design
- Debug performance issues

---

## Key Concepts

### Agent Loop Pattern

The agent loop is the core execution pattern:
- **Stateful:** Maintains conversation history
- **Iterative:** Can make multiple LLM calls
- **Tool-enabled:** Can execute functions
- **Autonomous:** Decides when to use tools

### Tool Definition

Tools must include:
- `@tool` decorator to register
- Type hints for parameters
- Docstring explaining what it does (LLM reads this!)

**Good tool docstring:**
```python
def circle_area(radius: float) -> float:
    """Calculate the area of a circle given its radius.
    
    Args:
        radius: The radius of the circle
    
    Returns:
        The area (π * r²)
    """
```

**Bad tool docstring:**
```python
def calc(r):
    """Calculates"""  # Too vague!
```

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'strands'` | `pip install strands-agents` |
| `No AWS credentials found` | Run `aws configure` or set environment variables |
| `ModuleNotFoundError: No module named 'strands_tools'` | `pip install strands-agents-tools` |
| Agent doesn't call tools | Check tool docstring clarity, ensure `@tool` decorator used |

---

## Next Steps

Continue to [Module 2: Model Providers](../02-model-providers/README.md) to learn how to swap between Bedrock, OpenAI, Anthropic, and Ollama without changing your agent code.

---

## FAQ

**What is the agent loop?**

The agent loop is the core execution pattern where an agent receives user input, calls the LLM to decide actions, optionally executes tools, and generates a response. This cycle repeats until the agent has enough information to answer.

**Do I need to install separate tools?**

The basic agent loop only requires `strands-agents`. Tools like `http_request` and `current_time` come from the separate `strands-agents-tools` package (`pip install strands-agents-tools`).

**How many times does the agent loop iterate?**

It depends on task complexity. A simple question might loop once. A task requiring multiple tool calls might loop 3-5 times. You can inspect `result.metrics` to see cycle count.

**Can I use Strands with models other than Bedrock?**

Yes. Strands is model-agnostic. Swap `BedrockModel` for `OpenAIModel`, `AnthropicModel`, or `OllamaModel`. Module 2 covers all providers.

**What's the difference between tools and skills?**

Tools are functions the agent can call (like `calculator` or `http_request`). Skills (Module 6) are instruction sets loaded on demand to guide multi-step workflows.

---

## Resources

- [Strands Agents Documentation](https://strandsagents.com/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Strands GitHub](https://github.com/strands-agents/sdk-python)
- [Agent Skills Specification](https://agentskills.io)

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
