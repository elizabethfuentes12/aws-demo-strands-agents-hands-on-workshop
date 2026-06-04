# Module 6: Export to Strands

Export your managed harness agent to a full Strands project. You keep the tools, memory, and configuration from the harness — and gain complete code control.

## The graduation path

```
Managed Harness (config) → Export → Strands Code (full control)
```

Start fast with configuration, then export to code when you need hooks, custom logic, or multi-agent patterns. The export preserves your tools, memory, and system prompt.

## Files

| File | Purpose |
|------|---------|
| `module-06-export.ipynb` | Walkthrough: export, review generated code, customize |

## How do I run it?

Open `module-06-export.ipynb` in **VS Code** or **JupyterLab** for the walkthrough, then export from a terminal:

```bash
agentcore export --harness CustomerServiceHarness --output ./exported-agent/
```

This generates a complete Strands project you can edit and redeploy.

**Prerequisites:** Module 5 completed (managed harness created).

## What's next

This completes Workshop 2. You now have a production agent with managed tools, memory, observability, and a path between config-driven and code-first development.
