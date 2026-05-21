# Module 5: Lifecycle Hooks

Intercepting and controlling tool execution with approval workflows, rate limiters, and custom validation logic.

![Lifecycle hooks flow showing before/after hooks around tool execution with approval decision](images/hooks-flow.svg)

---

## What You'll Learn

- **Lifecycle hooks** - Intercept agent behavior at key moments
- **Before tool call hooks** - Approve, modify, or cancel tool execution
- **After tool call hooks** - Inspect or modify tool results
- **Interrupt pattern** - Pause execution for user approval
- **Rate limiting** - Enforce maximum tool call limits
- **Custom validation** - Add business logic to tool execution

---

## Files

| File | Purpose |
|------|---------|
| [approval_interrupt.py](approval_interrupt.py) | File manager agent that requires approval before deleting files |
| [rate_limiter.py](rate_limiter.py) | Weather agent with 3-call-per-session limit on API calls |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the file manager with delete approval
python3 approval_interrupt.py

# Run the weather agent with rate limiter
python3 rate_limiter.py
```

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## How Lifecycle Hooks Work

Lifecycle hooks are callback functions that run at specific points during agent execution. They let you intercept, inspect, modify, or cancel operations.

**Hook execution flow:**

1. **User Request** → User sends a prompt
2. **Before Invocation Hook** → Runs at the start of each agent invocation
3. **LLM Call** → Agent calls the LLM
4. **Before Tool Call Hook** → Runs before each tool is executed (can cancel or modify)
5. **Tool Execution** → Tool runs (only if not canceled)
6. **After Tool Call Hook** → Runs after tool completes (can inspect/modify results)
7. **After Invocation Hook** → Runs at the end of agent invocation
8. **Response** → Returns to user

---

## Before Tool Call Hooks

These hooks run **before** a tool executes. You can:

- **Approve** - Allow the tool to run
- **Cancel** - Block execution with a custom message
- **Interrupt** - Pause and ask for user input
- **Modify** - Change tool parameters (advanced)

**Example: Delete approval**

```python
from strands import Agent, tool
from strands.hooks import BeforeToolCallEvent, HookProvider, HookRegistry

@tool
def delete_file(path: str) -> str:
    """Delete a file from the filesystem."""
    os.remove(path)
    return f"Deleted {path}"

class DeleteApprovalHook(HookProvider):
    """Only intercepts delete operations - all other file tools run freely."""
    
    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(BeforeToolCallEvent, self.check_delete)
    
    def check_delete(self, event: BeforeToolCallEvent) -> None:
        if event.tool_use["name"] != "delete_file":
            return  # Let other tools run freely
        
        approval = event.interrupt(
            "delete-approval",
            reason={"path": event.tool_use["input"]["path"]}
        )
        
        if approval.lower() != "y":
            event.cancel_tool = "User denied file deletion"

agent = Agent(
    tools=[list_files, read_file, write_file, delete_file],
    hooks=[DeleteApprovalHook()],
)
```

This hook intercepts **only** delete operations. When the agent tries to delete a file, execution pauses and prompts the user for approval.

---

## The Interrupt Pattern

The interrupt pattern pauses agent execution and waits for user input.

**How it works:**

```python
# Inside a BeforeToolCallEvent hook
approval = event.interrupt("interrupt-id", reason={"path": "/important/file.txt"})
```

This:
1. Stops agent execution
2. Returns an `AgentResult` with `stop_reason="interrupt"`
3. Includes interrupt details (ID and reason)

**Resuming execution:**

```python
while result.stop_reason == "interrupt":
    for interrupt in result.interrupts:
        approval = input(f"⚠️  Delete '{interrupt.reason['path']}'? (y/N): ")
        result = agent([
            {
                "interruptResponse": {
                    "interruptId": interrupt.id,
                    "response": approval,
                }
            }
        ])
```

The agent resumes from where it stopped, using the user's response to decide whether to proceed.

---

## Rate Limiting with Hooks

Hooks can enforce limits on tool usage.

**Example: 3-call limit per session**

```python
from strands.hooks import BeforeInvocationEvent, BeforeToolCallEvent

class LimitToolCounts(HookProvider):
    def __init__(self, max_calls: int = 3):
        self.max_calls = max_calls
        self.counts: dict[str, int] = {}
    
    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(BeforeInvocationEvent, self.reset)
        registry.add_callback(BeforeToolCallEvent, self.check)
    
    def reset(self, event: BeforeInvocationEvent) -> None:
        self.counts = {}  # Reset counts at each invocation
    
    def check(self, event: BeforeToolCallEvent) -> None:
        name = event.tool_use["name"]
        self.counts[name] = self.counts.get(name, 0) + 1
        if self.counts[name] > self.max_calls:
            event.cancel_tool = (
                f"'{name}' hit the {self.max_calls}-call limit. "
                "Do NOT call this tool again."
            )

agent = Agent(
    tools=[get_weather],
    hooks=[LimitToolCounts(max_calls=3)],
)
```

This hook tracks calls per tool name and cancels execution after 3 calls. The agent sees the cancellation message and knows not to retry.

---

## After Tool Call Hooks

These hooks run **after** a tool completes. You can:

- **Inspect results** - Log or analyze tool output
- **Modify results** - Change what the agent sees
- **Add metadata** - Attach timing or cost information

**Example: Logging**

```python
from strands.hooks import AfterToolCallEvent

class LoggingHook(HookProvider):
    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(AfterToolCallEvent, self.log_tool_call)
    
    def log_tool_call(self, event: AfterToolCallEvent) -> None:
        print(f"[LOG] Tool: {event.tool_use['name']}")
        print(f"[LOG] Input: {event.tool_use['input']}")
        print(f"[LOG] Output: {event.result}")
```

This logs every tool call with its input and output.

---

## Key Concepts

### HookProvider Pattern

Hooks are organized into `HookProvider` classes:

```python
class MyHook(HookProvider):
    def register_hooks(self, registry: HookRegistry) -> None:
        registry.add_callback(BeforeToolCallEvent, self.my_callback)
    
    def my_callback(self, event: BeforeToolCallEvent) -> None:
        # Your logic here
        pass
```

This keeps hooks modular and reusable.

### Hook Events

| Event | When | What You Can Do |
|-------|------|-----------------|
| `BeforeInvocationEvent` | Start of agent invocation | Initialize state, reset counters |
| `BeforeToolCallEvent` | Before each tool call | Approve, cancel, interrupt, modify |
| `AfterToolCallEvent` | After each tool call | Inspect, log, modify results |
| `AfterInvocationEvent` | End of agent invocation | Cleanup, finalize state |

### Canceling vs Interrupting

| Action | Effect | Use Case |
|--------|--------|----------|
| **Cancel** | Tool doesn't run, agent sees error message | Rate limits, permission checks |
| **Interrupt** | Pause and ask user | Manual approvals, confirmations |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Hook doesn't run | Check that `HookProvider` is added to `Agent(hooks=[...])` |
| Tool runs despite cancel | Ensure `event.cancel_tool` is set with a non-empty string |
| Interrupt loop never ends | Check that `interruptResponse` includes correct `interruptId` |
| Hook errors silently | Hooks run in agent loop - errors are caught and logged, check output |

---

## Next Steps

Continue to [Module 6: Plugins & Skills](../06-plugins-skills/README.md) to learn how to package and reuse agent components as modular plugins.

---

## Resources

- [Strands Hooks Documentation](https://strandsagents.com/latest/hooks/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Hook Events Reference](https://strandsagents.com/latest/hooks/events/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Interrupt Pattern Guide](https://strandsagents.com/latest/hooks/interrupts/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

## FAQ

**What's the difference between hooks and interrupts?**

Hooks are callback functions that run at specific points in the agent loop (before tool call, after tool call, etc.). Interrupts are a pattern you can use *within* a BeforeToolCallEvent hook to pause execution and wait for user input. Hooks are the mechanism; interrupts are one way to use that mechanism.

**When should I use hooks instead of custom tools?**

Use hooks when you need to intercept or control existing tools (approval workflows, rate limiting, logging). Use custom tools when you need to add new functionality. Hooks modify *how* tools run; tools define *what* the agent can do.

**Do hooks affect agent performance?**

Minimal impact. Hooks run synchronously during tool execution, so a slow hook will slow down the agent. Keep hook logic fast - if you need expensive operations (database writes, API calls), consider running them asynchronously or after the agent finishes.

**Can I add multiple hooks to the same agent?**

Yes. Hooks are processed in the order you add them to the `Agent(hooks=[...])` list. If multiple hooks register callbacks for the same event, they all run in sequence. If any hook cancels a tool, subsequent hooks still run, but the tool won't execute.

**How do I handle errors in hooks?**

Hook errors are caught by the agent loop and logged, but they don't stop execution. If a hook crashes, the agent continues as if the hook didn't run. To debug, add explicit error logging inside your hook callbacks, or wrap your logic in try/except blocks.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
