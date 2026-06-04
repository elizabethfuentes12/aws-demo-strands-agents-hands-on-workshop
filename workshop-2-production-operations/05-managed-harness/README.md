# Module 5: Managed Harness

Build the same customer service agent using AgentCore's config-driven managed harness. Define tools, memory, and behavior through configuration instead of code.

> **Note:** The managed harness is in preview. To use the CLI commands, install the preview channel: `npm install -g @aws/agentcore@preview`.

## Code-first vs. managed harness

| Aspect | Code-first (Modules 1-4) | Managed harness |
|--------|--------------------------|-----------------|
| Tools | `Agent(tools=[...])` | JSON config |
| Memory | `session_manager=...` | Config reference |
| System prompt | Python string | Config field |
| Deployment | `agentcore deploy` | `create-harness` API |
| Customization | Full Python | Config options only |

Use the managed harness for fast iteration without writing code. Graduate to code-first when you need hooks, custom logic, or multi-agent patterns.

## Files

| File | Purpose |
|------|---------|
| `module-05-managed-harness.ipynb` | Walkthrough: define config, create the harness |

## How do I run it?

Open `module-05-managed-harness.ipynb` in **VS Code** or **JupyterLab** and run the cells top to bottom.

**Prerequisites:** Modules 1-4 completed (Gateway deployed, Memory created).

## What's next

**[Module 6: Export to Strands](../06-export-to-strands/)** exports this harness to a full Strands project for complete code control.
