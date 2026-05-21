# Module 6: Plugins & Skills

Packaging reusable agent components and loading instructions on demand with the Skills pattern.

![Agent skills architecture showing skills plugin discovering and loading skill instructions](images/skills-architecture.svg)

---

## What You'll Learn

- **Plugins** - Bundle tools, hooks, and initialization logic together
- **Skills pattern** - Load instructions on demand instead of upfront
- **AgentSkills plugin** - Built-in skills loader
- **Skill definitions** - Markdown files with step-by-step instructions
- **Progressive disclosure** - Reduce system prompt bloat
- **Modular design** - Package and reuse agent components

---

## Files

| File | Purpose |
|------|---------|
| [customer_service.py](customer_service.py) | Customer service agent using AgentSkills plugin |
| [skills/refund-processing/SKILL.md](skills/refund-processing/SKILL.md) | Step-by-step refund processing instructions |
| [skills/order-tracking/SKILL.md](skills/order-tracking/SKILL.md) | Order tracking workflow |
| [skills/account-troubleshooting/SKILL.md](skills/account-troubleshooting/SKILL.md) | Account issue resolution steps |
| [skills/pdf-processing/SKILL.md](skills/pdf-processing/SKILL.md) | PDF document handling instructions |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the customer service agent
python3 customer_service.py
```

**Try these queries:**
- "I want a refund for order ORD-5521"
- "Where is my package TRK-887766?"
- "I can't log into my account"

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## What Are Plugins?

Plugins are reusable packages that extend agent behavior. A plugin can bundle:

- **Tools** - Functions the agent can call
- **Hooks** - Lifecycle callbacks for validation or logging
- **Initialization logic** - Setup code that runs when the plugin loads

**Example: Custom plugin**

```python
from strands import Agent, tool
from strands.plugins import Plugin

class DatabasePlugin(Plugin):
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
    
    def initialize(self, agent: Agent):
        # Setup runs when plugin loads
        self.db = connect(self.connection_string)
        agent.tools.append(self.query_db)
    
    @tool
    def query_db(self, sql: str) -> str:
        """Run a SQL query against the database."""
        return self.db.execute(sql).fetchall()

agent = Agent(plugins=[DatabasePlugin("postgresql://localhost/mydb")])
```

Plugins keep agent setup modular and reusable across projects.

---

## What Are Skills?

Skills are **markdown files** containing step-by-step instructions for specific workflows. Instead of loading all instructions into the system prompt upfront, skills are loaded on demand when the agent needs them.

**Benefits:**

- **Reduce prompt bloat** - Only load relevant instructions
- **Easier maintenance** - Update one skill file instead of a monolithic prompt
- **Clear separation** - Each skill is a standalone workflow
- **Version control friendly** - Markdown files track changes cleanly

**Skill file structure:**

```markdown
---
name: refund-processing
description: Step-by-step process for handling customer refund requests
---

# Refund Processing

Follow these steps when a customer requests a refund:

1. **Look up the customer** using `lookup_customer` to verify their identity
2. **Get the order details** using `get_order_history` to find the specific order
3. **Check the return window** - orders are eligible within 30 days of delivery
4. **Confirm the refund** with the customer before processing
5. **Process the refund** using `process_refund`
6. **Set expectations** - refunds take 3-5 business days

## Important Notes
- Never process a refund without confirming details first
- If order total exceeds $500, supervisor review is required
```

---

## Using AgentSkills Plugin

The `AgentSkills` plugin loads skills from a directory and makes them available to the agent.

**Setup:**

```python
from strands import Agent, AgentSkills

skills_plugin = AgentSkills(skills=["./skills"])

agent = Agent(
    tools=[lookup_customer, get_order_history, process_refund],
    plugins=[skills_plugin],
    system_prompt=SYSTEM_PROMPT,
)
```

**How it works:**

1. **Discovery** - Plugin scans `./skills` folder for subdirectories containing `SKILL.md` files
2. **Registration** - Each skill becomes available as a tool the agent can activate
3. **On-demand loading** - When agent activates a skill, instructions load into context
4. **Guided execution** - Agent follows skill instructions step-by-step

---

## Skills Directory Structure

```
skills/
├── refund-processing/
│   └── SKILL.md
├── order-tracking/
│   └── SKILL.md
├── account-troubleshooting/
│   └── SKILL.md
└── pdf-processing/
    └── SKILL.md
```

Each skill is in its own folder with a `SKILL.md` file containing:

- **Frontmatter** - YAML metadata (name, description)
- **Instructions** - Markdown content with numbered steps
- **Notes** - Edge cases, warnings, special handling

---

## Example: Refund Processing Skill

From `skills/refund-processing/SKILL.md`:

```markdown
---
name: refund-processing
description: Step-by-step process for handling customer refund requests, including order verification, return window checks, and refund issuance.
---

# Refund Processing

Follow these steps when a customer requests a refund:

1. **Look up the customer** using `lookup_customer` to verify their identity and account status.

2. **Get the order details** using `get_order_history` to find the specific order they want refunded.

3. **Check the return window.** Orders are eligible for a refund within 30 days of delivery. Use the delivered_date from the order data to determine eligibility - do not ask the customer for this information.

4. **Confirm the refund** with the customer. Briefly state the order ID, item, and refund amount, then ask for a yes/no to proceed. Keep it short.

5. **Process the refund** using `process_refund` with the order ID and confirmed amount.

6. **Set expectations.** Let the customer know refunds typically take 3-5 business days to appear on their statement.

## Important Notes
- Never process a refund without confirming the details with the customer first.
- If the order total exceeds $500, inform the customer that a supervisor review is required and the refund will be processed within 24 hours.
```

When a customer requests a refund, the agent activates this skill and follows these exact steps.

---

## Key Concepts

### Progressive Disclosure

Instead of this (all instructions upfront):

```python
SYSTEM_PROMPT = """
You are a customer service agent.

For refunds, follow these 6 steps: [...]
For order tracking, follow these 5 steps: [...]
For account issues, follow these 7 steps: [...]
For password resets, follow these 4 steps: [...]
[... 10 more workflows ...]
"""
```

Use this (load on demand):

```python
SYSTEM_PROMPT = """
You are a customer service agent.
When a customer needs help, activate the appropriate skill for step-by-step guidance.
"""

skills_plugin = AgentSkills(skills=["./skills"])
```

The agent only loads the refund skill when needed, keeping context focused.

### When to Use Skills

| Use Skills When | Use System Prompt When |
|-----------------|------------------------|
| Multi-step workflows with clear sequences | General behavior guidelines |
| Domain-specific procedures (refunds, escalations) | Tone and personality ("be professional and warm") |
| Instructions that change frequently | Core agent identity ("You are a customer service agent") |
| Conditional logic with edge cases | High-level goals ("solve customer problems efficiently") |

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Skills not loading | Check that `SKILL.md` files exist in subdirectories under `./skills` |
| Agent doesn't activate skills | Ensure `AgentSkills` plugin is in `Agent(plugins=[...])` |
| Skill instructions too long | Break into smaller sub-skills with clear boundaries |
| Agent skips steps | Make instructions more explicit ("DO X before Y") |

---

## Next Steps

Continue to [Module 7: Steering Handlers](../07-steering-handlers/README.md) to learn how to dynamically modify agent behavior mid-execution with context-aware steering logic.

---

## Resources

- [Strands Plugins Documentation](https://strandsagents.com/latest/plugins/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Agent Skills Specification](https://agentskills.io?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Skills Pattern Guide](https://strandsagents.com/latest/skills/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

## FAQ

**What's the difference between plugins and skills?**

Plugins are Python classes that bundle tools, hooks, and initialization logic together. Skills are markdown files containing step-by-step instructions that the agent loads on demand. Plugins extend what the agent *can* do (new tools/hooks); skills extend what the agent *knows how* to do (workflows and procedures).

**When should I use skills instead of putting instructions in the system prompt?**

Use skills when you have multiple distinct workflows (refunds, order tracking, troubleshooting) that don't all need to be loaded at once. This reduces prompt bloat and keeps context focused. Use the system prompt for core agent identity, tone, and high-level goals that apply to every conversation.

**What's the format of a skill file?**

Skills are markdown files with YAML frontmatter. The frontmatter contains `name` and `description` fields. The body contains step-by-step instructions in markdown format. Skills can include numbered lists, code examples, notes, and warnings. See `skills/refund-processing/SKILL.md` for a complete example.

**How does the agent discover available skills?**

When you add `AgentSkills(skills=["./skills"])` to your agent's plugins, the plugin scans the `./skills` directory for subdirectories containing `SKILL.md` files. Each skill becomes available as a tool the agent can activate. The skill's `description` field from the frontmatter is used as the tool docstring, so the LLM can decide when to activate it.

**Can I use skills with other frameworks besides Strands?**

The Skills pattern is defined by the [Agent Skills Specification](https://agentskills.io?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el) and is framework-agnostic. Strands provides the `AgentSkills` plugin for convenience, but you can implement the same pattern in LangGraph, AutoGen, or custom agent frameworks by loading markdown files and injecting them into context when needed.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
