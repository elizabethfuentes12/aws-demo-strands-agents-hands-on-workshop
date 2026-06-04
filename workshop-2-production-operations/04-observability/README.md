# Module 4: Observability

Explore the observability AgentCore provides out of the box. View traces in X-Ray, metrics in CloudWatch, and structured logs — no manual instrumentation in your agent code.

## What you get automatically

| Signal | Where | What you see |
|--------|-------|--------------|
| Traces | AWS X-Ray / CloudWatch | Full execution flow: model calls, tool invocations, latency |
| Logs | CloudWatch Logs | Structured JSON logs for each agent cycle |
| Metrics | CloudWatch Metrics | Invocation count, latency, errors, token usage |

## Files

| File | Purpose |
|------|---------|
| `module-04-observability.ipynb` | Walkthrough: view logs, read trace structure, query metrics |

## How do I run it?

Open `module-04-observability.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom. View live logs from a terminal:

```bash
agentcore logs --follow      # stream live
agentcore logs --since 5m    # last 5 minutes
```

**Prerequisites:** Modules 1-3 completed (agent deployed and running through the Gateway).

## What's next

**[Module 5: Managed Harness](../05-managed-harness/)** rebuilds the same agent through configuration instead of code.
