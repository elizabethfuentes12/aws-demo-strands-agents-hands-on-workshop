# Module 4: Callbacks & Streaming

Real-time streaming agent responses and integrating with web frameworks like FastAPI.

![Agent streaming flow showing user request through LLM processing to multiple output modes](images/streaming-flow.svg)

---

## What You'll Learn

- **Default streaming** - How agents stream text to terminal by default
- **Custom callback handlers** - Intercept and route agent events
- **Silent mode** - Run agents programmatically without output
- **FastAPI integration** - Build real-time HTTP streaming endpoints
- **Event types** - Understanding data chunks, tool calls, messages, and results
- **Production patterns** - Async streaming for web applications

---

## Files

| File | Purpose |
|------|---------|
| [callbacks_streaming.py](callbacks_streaming.py) | Default, custom, and silent callback handlers |
| [fastapi_streaming.py](fastapi_streaming.py) | Real FastAPI streaming endpoint (~20 lines) |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run callback examples
python3 callbacks_streaming.py

# Run FastAPI server
uvicorn fastapi_streaming:app --reload

# Test the endpoint
curl -X POST http://localhost:8000/stream \
    -H "Content-Type: application/json" \
    -d '{"prompt": "What is 1024 * 768?"}'
```

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

**Note:** `strands-agents-tools` is a separate package that provides pre-built community tools like `calculator`.

---

## How Streaming Works

By default, Strands agents stream responses in real time. As the LLM generates text, it flows directly to stdout. This is handled by a **callback handler** - a function called for every event the agent produces.

**Event flow:**

1. **User Request** → User sends a prompt to the agent
2. **Agent** → Agent receives the prompt and calls the LLM
3. **LLM Streaming** → LLM generates text chunks in real time
4. **Callback Handler** → Receives events: data chunks, tool calls, messages, results
5. **Output Modes** → Routes to terminal (default), FastAPI (HTTP stream), or silent mode (programmatic)

---

## Default Streaming Behavior

No callback handler specified means text streams to stdout automatically.

```python
from strands import Agent
from strands_tools import calculator

agent = Agent(tools=[calculator])
agent("What is 1024 * 768?")
```

You see text appear as the model generates it. Tool calls show inline. This is the default `PrintingCallbackHandler`.

---

## Custom Callback Handlers

A callback handler is a function that accepts `**kwargs`. The SDK calls it for every event.

**Key event types:**

| Event | Description |
|-------|-------------|
| `data` | Text chunk from the model (streaming) |
| `current_tool_use` | Dict with `"name"` when a tool is being called |
| `message` | Complete message object when one is finished |
| `result` | Final AgentResult when the loop finishes |

**Example: Buffered messages**

```python
def message_buffer_handler(**kwargs):
    if "message" in kwargs and kwargs["message"].get("role") == "assistant":
        print(json.dumps(kwargs["message"], indent=2, default=str))

agent = Agent(
    tools=[calculator],
    callback_handler=message_buffer_handler,
)

agent("What is 2 to the power of 16, minus 1?")
```

This buffers text and only shows complete messages - useful for chat interfaces where you want polished responses instead of raw streaming fragments.

---

## Silent Mode

Set `callback_handler=None` to run agents silently. Nothing prints. You get the result back programmatically.

```python
agent = Agent(
    tools=[calculator],
    callback_handler=None,
)

result = agent("What is 42 * 42?")
print(f"Captured result: {result}")
```

**When to use silent mode:**

- Multi-agent systems where sub-agents run silently while the orchestrator streams to the user
- Batch processing where you capture results without terminal output
- Testing where you want to inspect results programmatically

---

## FastAPI Streaming Endpoint

Build a real-time HTTP streaming endpoint in ~20 lines.

```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from strands import Agent
from strands_tools import calculator

app = FastAPI()

class PromptRequest(BaseModel):
    prompt: str

@app.post("/stream")
async def stream_response(request: PromptRequest):
    async def generate():
        agent = Agent(tools=[calculator], callback_handler=None)
        async for event in agent.stream_async(request.prompt):
            if "data" in event:
                yield event["data"]
    
    return StreamingResponse(generate(), media_type="text/plain")
```

**Run the server:**

```bash
uvicorn fastapi_streaming:app --reload
```

**Test with curl:**

```bash
curl -X POST http://localhost:8000/stream \
    -H "Content-Type: application/json" \
    -d '{"prompt": "What is 1024 * 768?"}'
```

You'll see text stream in real time, character by character, just like in the terminal.

---

## Async Streaming Pattern

For async environments (FastAPI, asyncio), use `stream_async`:

```python
async for event in agent.stream_async(prompt):
    if "data" in event:
        yield event["data"]
```

This is a generator that yields events as they happen. Perfect for web frameworks that support async streaming responses.

---

## Key Concepts

### Event-Driven Architecture

Callback handlers make agents event-driven. Every action the agent takes triggers an event:

- LLM generates a text chunk → `data` event
- Agent calls a tool → `current_tool_use` event
- Agent finishes a message → `message` event
- Agent finishes the loop → `result` event

You decide what to do with each event.

### When to Use Each Pattern

| Pattern | Use Case |
|---------|----------|
| **Default streaming** | Terminal CLI, debugging, interactive development |
| **Custom callback** | Chat interfaces, buffered messages, custom logging |
| **Silent mode** | Batch processing, multi-agent orchestration, testing |
| **FastAPI async** | Real-time web APIs, streaming chat endpoints, production services |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'fastapi'` | `pip install fastapi uvicorn` |
| Streaming stops mid-response | Check network timeout settings (default: 30s) |
| FastAPI endpoint returns all text at once | Make sure you're using `StreamingResponse` and `yield` |
| Async streaming doesn't work | Use `stream_async`, not the regular call method |

---

## Next Steps

Continue to [Module 5: Lifecycle Hooks](../05-lifecycle-hooks/README.md) to learn how to intercept and control tool execution with approval workflows and rate limiters.

---

## Resources

- [Strands Callbacks Documentation](https://strandsagents.com/latest/callbacks/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [FastAPI Streaming Responses](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)
- [Async Patterns with Strands](https://strandsagents.com/latest/async/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

## FAQ

**Why does streaming stop mid-response?**

Check network timeout settings. Default is 30 seconds. For long-running operations, increase timeout or use async patterns.

**How do I send streaming responses to a web frontend?**

Use the FastAPI pattern from `fastapi_streaming.py`. It returns a `StreamingResponse` that browsers can consume via Server-Sent Events or fetch streams.

**Can I stream to multiple destinations?**

Yes. Your custom callback handler can write to multiple outputs (terminal, file, websocket). Just implement the logic in your callback function.

**What's the performance overhead of streaming?**

Minimal. Streaming sends text as it's generated, so total time is similar to non-streaming. User perception improves because they see output immediately.

**Do I need FastAPI for production streaming?**

No. Any async-capable web framework works (FastAPI, Starlette, aiohttp). The pattern is: async generator → streaming response.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
