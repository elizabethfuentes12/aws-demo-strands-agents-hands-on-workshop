# Module 8: Conversation Management

Managing long-running conversations and context limits with sliding windows and intelligent summarization - keep agents responsive without hitting token limits.

![Conversation management strategies: sliding window, summarization, and cost-optimized approaches](images/conversation-mgmt-flow.svg)

---

## What You'll Learn

- **Context window limits** - Why long conversations break and how to detect them
- **Sliding window** - Drop old messages when context fills up
- **Summarization** - Compress old messages with LLM summarization
- **Cost optimization** - Use cheap models (Haiku) for summarization only
- **Trade-offs** - Speed vs context retention vs cost
- **Configuration** - `window_size`, `summary_ratio`, `preserve_recent_messages`

---

## Files

| File | Purpose |
|------|---------|
| [sliding_window_simple.py](sliding_window_simple.py) | Sliding window: drops old messages after 20 turns |
| [summarizing_simple.py](summarizing_simple.py) | Summarization: compresses old messages, preserves recent 10 |
| [custom_summarizer.py](custom_summarizer.py) | Cost-optimized: uses cheap Haiku model for summarization |
| [customer_service_tools.py](customer_service_tools.py) | Mock tools for customer service domain |
| [steering_handlers.py](steering_handlers.py) | Refund workflow and tone guardrails |
| [skills/](skills/) | Skill definitions for customer service workflows |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run sliding window demo
python3 sliding_window_simple.py

# Run summarization demo
python3 summarizing_simple.py
```

**Try this:** Have a long conversation (30+ turns) and watch how each strategy manages context differently.

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## The Problem

LLMs have fixed context windows. When conversations grow too long, you hit the limit and can't send more messages. Context window overflow causes:
- Agent crashes with token limit errors
- Increased latency as context fills up
- Higher costs from processing long histories
- Stale information that's no longer relevant

---

## Strategy 1: Sliding Window (Fast, Loses Context)

Drop old messages when context is full. Keep only the most recent N messages.

**How it works:**
1. Set `window_size` (e.g., 20 messages)
2. When conversation exceeds window size, drop oldest messages
3. Agent only sees recent context

**Implementation:**

```python
from strands.agent.conversation_manager import SlidingWindowConversationManager

agent = Agent(
    conversation_manager=SlidingWindowConversationManager(
        window_size=20,              # Keep only 20 most recent messages
        should_truncate_results=True, # Also truncate long tool results
    )
)
```

**Trade-offs:**
- ✅ Fast - no LLM calls, instant truncation
- ✅ Free - no summarization cost
- ❌ Loses old context - agent forgets early conversation
- ❌ No semantic understanding - drops messages mechanically

**When to use:**
- Short-lived conversations (< 50 turns)
- Low-cost applications
- Conversations where old context isn't needed

---

## Strategy 2: Summarization (Slower, Retains Info)

Compress old messages with LLM summarization. Keep recent messages as-is.

**How it works:**
1. Set `summary_ratio` (fraction of messages to summarize, e.g., 0.3 = first 30%)
2. Set `preserve_recent_messages` (e.g., 10 most recent messages stay as-is)
3. When context fills, oldest messages get summarized by LLM
4. Summary replaces old messages, recent messages stay intact

**Implementation:**

```python
from strands.agent.conversation_manager import SummarizingConversationManager

agent = Agent(
    conversation_manager=SummarizingConversationManager(
        summary_ratio=0.3,            # Summarize oldest 30% of messages
        preserve_recent_messages=10,  # Keep last 10 messages as-is
    )
)
```

**Trade-offs:**
- ✅ Retains semantic information - key facts preserved
- ✅ Agent remembers old context - better continuity
- ❌ Slower - LLM call needed for summarization
- ❌ Costs tokens - summarization uses your main model

**When to use:**
- Long conversations (100+ turns)
- Context matters - customer support, tutoring, project planning
- Budget allows summarization cost

---

## Strategy 3: Cost-Optimized Summarization

Use a cheap model (Haiku) for summarization, main model for agent.

**How it works:**
1. Create separate agent with cheap model (Haiku)
2. Pass that agent to `SummarizingConversationManager`
3. Main agent uses expensive model (Sonnet/Opus), summarizer uses cheap model

**Implementation:**

```python
from strands import Agent
from strands.models import BedrockModel
from strands.agent.conversation_manager import SummarizingConversationManager

# Cheap model for summarization only
summarizer = Agent(
    model=BedrockModel(
        model_id="us.anthropic.claude-haiku-4-20250514-v1:0",
    )
)

# Main agent with expensive model
agent = Agent(
    conversation_manager=SummarizingConversationManager(
        summary_ratio=0.4,
        preserve_recent_messages=8,
        summarization_agent=summarizer,  # Use cheap model here
    )
)
```

**Trade-offs:**
- ✅ Cost-effective - summarization is cheap
- ✅ Still retains context - better than sliding window
- ⚠️ Slightly lower quality summaries - Haiku less capable than Sonnet
- ❌ More complex setup - two models to configure

**When to use:**
- High-volume applications (many users, many conversations)
- Long conversations + budget constraints
- Acceptable to trade summary quality for cost

---

## Comparison Table

| Strategy | Speed | Cost | Context Retention | Best For |
|----------|-------|------|-------------------|----------|
| **Sliding Window** | Instant | Free | Poor (mechanical drop) | Short sessions, low budget |
| **Summarization** | Slow (LLM call) | High (main model) | Good (semantic compression) | Long sessions, context matters |
| **Cheap Summarization** | Slow (LLM call) | Low (Haiku) | Medium (compressed but retained) | High-volume, budget-conscious |

---

## Configuration Parameters

### SlidingWindowConversationManager

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `window_size` | int | 50 | Max messages to keep in context |
| `should_truncate_results` | bool | False | Truncate long tool results to save space |

### SummarizingConversationManager

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `summary_ratio` | float | 0.3 | Fraction of old messages to summarize (0.0-1.0) |
| `preserve_recent_messages` | int | 10 | Number of recent messages to keep as-is |
| `summarization_agent` | Agent | None | Optional: use separate agent for summarization |

---

## How to Choose

**Decision tree:**

1. **Are conversations < 50 turns?** → Use **Sliding Window**
2. **Do you need to remember old context?** → Yes: continue, No: use **Sliding Window**
3. **Is cost a concern?** → No: use **Summarization**, Yes: use **Cheap Summarization**
4. **Is latency critical?** → Yes: use **Sliding Window**, No: use **Summarization**

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Agent forgets old context | Using sliding window | Switch to summarization strategy |
| High costs from long conversations | Summarizing with expensive model | Use cheap summarization with Haiku |
| Slow responses in long conversations | LLM summarization adds latency | Use sliding window or increase `summary_ratio` to summarize less frequently |
| Context limit errors still occur | Window size or summary ratio too high | Reduce `window_size` or increase `summary_ratio` |
| Summaries miss important details | Haiku model not capturing nuance | Use main model for summarization or increase `preserve_recent_messages` |

---

## Best Practices

1. **Start with sliding window** - simplest, fastest, works for most use cases
2. **Monitor conversation length** - log `len(agent.messages)` to track context usage
3. **Test summarization quality** - verify important facts survive summarization
4. **Set preserve_recent_messages carefully** - too low loses context, too high defeats summarization
5. **Use cheap summarization for production** - Haiku is 95% as good at 1/10 the cost

---

## Next Steps

Continue to [Module 9: Session Managers](../09-session-managers/README.md) to learn how to persist conversation state across sessions, save agent memory to databases, and resume conversations after restarts.

---

## Resources

- [Strands Conversation Management Documentation](https://strandsagents.com/latest/conversation-management/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Context Window Strategies (AWS Blog)](https://aws.amazon.com/blogs/machine-learning/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**When should I use sliding window instead of summarization?**

Use sliding window when: (1) conversations are short (<50 turns), (2) old context isn't needed (e.g., ephemeral chat), (3) cost/latency are critical. Use summarization when: (1) conversations are long (100+ turns), (2) agent must remember earlier context (e.g., customer support ticket), (3) you can afford the summarization cost. Sliding window is instant and free but loses information; summarization preserves semantics but adds latency and cost.

**How do I choose the right window_size or summary_ratio?**

Start with defaults (`window_size=50`, `summary_ratio=0.3`) and monitor `len(agent.messages)` during testing. If the agent forgets important context, increase window size or decrease summary ratio (summarize less). If you hit token limits or costs are too high, decrease window size or increase summary ratio (summarize more). Typical ranges: `window_size` 20-100, `summary_ratio` 0.2-0.5.

**Does summarization work with all model providers?**

Yes. `SummarizingConversationManager` works with any model provider (Bedrock, Anthropic, OpenAI, Ollama). When using `summarization_agent`, both the main agent and summarizer can use different models or providers. Example: main agent on Bedrock Sonnet, summarizer on Bedrock Haiku.

**How much does summarization cost compared to sliding window?**

Sliding window is free (no LLM calls). Standard summarization costs depend on your main model - if using Sonnet, each summary call costs the same as any other Sonnet invocation. Cheap summarization with Haiku reduces cost by ~90% compared to Sonnet summarization. For a 100-turn conversation with `summary_ratio=0.3`, expect ~1-3 summary calls. Monitor costs in production and adjust `summary_ratio` or switch to cheaper model if needed.

**Can I combine sliding window and summarization?**

No, you choose one `conversation_manager` per agent. However, you can approximate a hybrid by using `SummarizingConversationManager` with aggressive settings: high `summary_ratio` (e.g., 0.5) and low `preserve_recent_messages` (e.g., 5). This summarizes aggressively and keeps only very recent messages, mimicking a tighter window while retaining some semantic compression. For most cases, pick one strategy based on the decision tree above.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
