# Module 7: Steering Handlers

Dynamically modifying agent behavior mid-execution with context-aware steering logic - programmable guardrails for AI agents.

![Steering handler execution flow: decision points, guidance injection, and re-processing loops](images/steering-flow.svg)

---

## What You'll Learn

- **Steering handlers** - Intercept and modify agent behavior at decision points
- **Deterministic steering** - Fast, rule-based guardrails without LLM calls
- **LLM-based steering** - Flexible, context-aware guardrails with AI evaluation
- **Before tool steering** - Validate tool calls before execution
- **After model steering** - Validate agent responses before returning to user
- **Context providers** - Access conversation history and tool call ledgers in handlers
- **Composition** - Stack multiple handlers on a single agent

---

## Files

| File | Purpose |
|------|---------|
| [customer_service_steering.py](customer_service_steering.py) | Main agent with two steering handlers (refund workflow + tone guardrail) |
| [customer_service_tools.py](customer_service_tools.py) | Mock tools for customer service domain |
| [steering_handlers.py](steering_handlers.py) | RefundWorkflowHandler (deterministic) and ToneGuardrailHandler (LLM-based) |
| [skills/](skills/) | Skill definitions for customer service workflows |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the customer service agent with steering
python3 customer_service_steering.py
```

**Try these:**
- "I want a refund for order ORD-5521"
- "Where is my package TRK-887766?"
- Try being rude to see the tone guardrail in action

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## How Steering Works

Steering handlers intercept the agent loop at key decision points to inject guidance or block execution. Think of them as programmable guardrails.

**Steering execution flow:**

1. **User Request** → User sends a prompt
2. **Agent** → Agent receives and processes the request
3. **LLM Processing** → Agent calls LLM to generate next action
4. **Steering Handler** → Intercepts before tool execution or after LLM response
5. **Decision** → Pass (allow execution) or Guide (inject feedback and re-process)
6. **Tool Execution** → If Pass: tool runs; if Guide: loop back to LLM with guidance
7. **Response** → Final answer returned to user

---

## Deterministic Steering Handler

Deterministic handlers use rule-based logic - no LLM calls, just code. Fast and predictable.

**Example: Refund workflow enforcement**

```python
from strands.vended_plugins.steering import (
    SteeringHandler, Guide, Proceed, LedgerProvider
)

class RefundWorkflowHandler(SteeringHandler):
    name = "refund-workflow"
    
    def __init__(self):
        super().__init__(context_providers=[LedgerProvider()])
    
    async def steer_before_tool(self, *, agent, tool_use, **kwargs):
        if tool_use.get("name") != "process_refund":
            return Proceed(reason="Not a refund operation")
        
        # Check that customer was looked up first
        ledger = self.steering_context.data.get("ledger", {})
        tool_calls = ledger.get("tool_calls", [])
        
        customer_verified = any(
            c["tool_name"] == "lookup_customer" and c["status"] == "success"
            for c in tool_calls
        )
        if not customer_verified:
            return Guide(
                reason="You must look up the customer with lookup_customer "
                "before processing a refund."
            )
        
        # Additional validation: order history, refund amount
        # ...
        
        return Proceed(reason="Refund workflow validated")
```

This handler enforces a strict order: `lookup_customer` → `get_order_history` → `process_refund`. If the agent tries to skip steps, the handler blocks execution and provides guidance.

---

## LLM-Based Steering Handler

LLM-based handlers use a secondary LLM call to evaluate agent behavior. More flexible, but adds latency.

**Example: Tone guardrail**

```python
from strands.vended_plugins.steering import LLMSteeringHandler

class ToneGuardrailHandler(LLMSteeringHandler):
    name = "tone-guardrail"
    
    def __init__(self):
        super().__init__(
            system_prompt="""You are evaluating a customer service agent's responses.
Ensure the agent follows these communication guidelines:

- Don't overpromise or guarantee specific timelines beyond what the system confirms
- Don't blame the customer, other departments, or third parties
- Acknowledge the customer's frustration before jumping to solutions
- Don't offer discounts, credits, or compensation beyond what's in the workflow instructions
- Keep responses concise and actionable - no walls of text
- Never share internal system details, error codes, or technical jargon with the customer

If the agent violates any of these, provide specific guidance on what to fix."""
        )
    
    async def steer_after_model(self, **kwargs):
        # Calls the secondary LLM with the system prompt above
        # Returns Proceed() if response is acceptable
        # Returns Guide(reason="...") if response needs revision
        return await super().steer_after_model(**kwargs)
```

This handler intercepts every agent response before it reaches the user. The secondary LLM evaluates tone, checks for violations, and guides corrections if needed.

---

## Steering Actions

Handlers return one of two actions:

| Action | Effect | When to Use |
|--------|--------|-------------|
| `Proceed(reason="...")` | Allow execution to continue | Validation passed |
| `Guide(reason="...")` | Block execution, inject feedback into agent context, re-process | Validation failed |

When a handler returns `Guide`, the agent receives the guidance message and generates a new response. This can loop multiple times until validation passes.

---

## Steering Points

Handlers can intercept at two points:

| Steering Point | Method | When It Runs | Use Case |
|----------------|--------|--------------|----------|
| **Before Tool** | `steer_before_tool()` | Before each tool call executes | Validate tool parameters, enforce workflow order, check permissions |
| **After Model** | `steer_after_model()` | After LLM generates response, before returning to user | Validate tone, check for prohibited content, enforce response format |

---

## Context Providers

Context providers give handlers access to conversation state:

| Provider | What It Provides | Use Case |
|----------|------------------|----------|
| `LedgerProvider` | Full history of tool calls and results | Validate workflow order, check tool call patterns |
| `ConversationProvider` | Complete conversation history | Validate against conversation context, check for repetition |

**Example:**

```python
class RefundWorkflowHandler(SteeringHandler):
    def __init__(self):
        super().__init__(context_providers=[LedgerProvider()])
    
    async def steer_before_tool(self, *, tool_use, **kwargs):
        ledger = self.steering_context.data.get("ledger", {})
        tool_calls = ledger.get("tool_calls", [])
        # Validate against tool call history
```

---

## Composing Handlers

Multiple handlers compose together - each runs in sequence:

```python
agent = Agent(
    tools=[lookup_customer, get_order_history, process_refund],
    plugins=[
        skills_plugin,              # On-demand workflow instructions
        RefundWorkflowHandler(),    # Deterministic: enforce refund steps
        tone_handler,               # LLM-based: enforce communication quality
    ],
)
```

If any handler returns `Guide`, execution stops and guidance is injected. If all handlers return `Proceed`, execution continues.

---

## Key Concepts

### Deterministic vs LLM-Based

| Type | Speed | Flexibility | Cost | Use Case |
|------|-------|-------------|------|----------|
| **Deterministic** | Fast (no LLM call) | Fixed rules | Free | Workflow order, data validation, permissions |
| **LLM-based** | Slower (secondary LLM call) | Adaptive | Costs tokens | Tone evaluation, content moderation, complex logic |

### When to Use Steering

- **Workflow enforcement** - Multi-step processes with strict ordering
- **Guardrails** - Prevent prohibited content, tone violations, or dangerous operations
- **Data validation** - Ensure tool parameters match expected formats or ranges
- **Approval workflows** - Require human approval for specific actions
- **Rate limiting** - Enforce maximum tool call limits (can also use hooks for this)

### Steering vs Hooks

| Feature | Steering | Hooks |
|---------|----------|-------|
| **Purpose** | Guide agent behavior with feedback loops | Observe, log, approve, or cancel tool calls |
| **Feedback** | Injects guidance into agent context | Returns error message or cancels execution |
| **LLM aware** | Yes - guidance becomes part of LLM context | No - agent sees cancellation as error |
| **Best for** | Correcting agent behavior, enforcing workflows | Logging, approval workflows, rate limiting |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Handler doesn't run | Check that handler is added to `Agent(plugins=[...])` |
| Handler runs but doesn't block | Ensure `return Guide(reason="...")` not `return Proceed()` |
| Infinite guidance loop | Check that guidance message is actionable - agent needs clear instructions to fix the issue |
| Handler runs on every tool call | Add `if tool_use.get("name") != "target_tool": return Proceed()` to filter |
| LLM-based handler too slow | Consider deterministic handler if logic is rule-based |

---

## Next Steps

Continue to [Module 8: Conversation Management](../08-conversation-mgmt/README.md) to learn how to manage long-running conversations, memory windows, and context limits.

---

## Resources

- [Strands Steering Documentation](https://strandsagents.com/latest/steering/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Steering Handler API Reference](https://strandsagents.com/latest/api/steering/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

## FAQ

**What's the difference between steering handlers and hooks?**

Steering handlers inject guidance back into the agent's context when validation fails, allowing the agent to self-correct. Hooks simply cancel execution with an error message - the agent sees it as a failure, not actionable feedback. Use steering for corrective workflows; use hooks for binary approve/deny decisions.

**When should I use deterministic steering instead of LLM-based?**

Use deterministic steering when your logic is rule-based and doesn't require contextual understanding: workflow order, data validation, permissions checks. Use LLM-based steering when you need semantic evaluation: tone, content appropriateness, complex policy checks. Deterministic is faster and cheaper.

**Can steering handlers modify tool parameters?**

Not directly. Handlers return `Proceed()` or `Guide()`. If you return `Guide`, the agent receives feedback and may generate a new tool call with corrected parameters. If you need to automatically fix parameters, consider using a hook with parameter mutation (advanced pattern not covered here).

**How many times can a steering handler loop before giving up?**

The agent's `max_cycles` parameter controls this. Default is typically 25 cycles. If guidance loops exceed this, the agent stops with a max cycles error. Write clear, actionable guidance to avoid excessive loops.

**Do steering handlers work with multi-agent systems?**

Yes. Each agent has its own steering handlers. In a delegation pattern, the parent agent's handlers don't affect child agents. In a graph pattern, each node can have its own handlers.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
