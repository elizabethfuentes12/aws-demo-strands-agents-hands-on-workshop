# Module 12: Agent Swarms

Autonomous multi-agent collaboration - agents hand off to each other dynamically without predefined execution order, enabling adaptive problem-solving.

![Agent swarm showing triage agent routing incident to specialized agents (log analyst, metrics analyst, deployment reviewer) who collaborate autonomously](images/swarm-flow.svg)

---

## What You'll Learn

- **Swarm pattern** - Agents autonomously decide who to hand off to next
- **No predefined order** - Execution flow emerges from agent decisions
- **Context sharing** - Agents build on each other's discoveries
- **Safety bounds** - max_handoffs, max_iterations, execution_timeout
- **Handoff detection** - Prevent infinite loops and repetitive handoffs
- **Swarm vs Graph** - When to use dynamic vs deterministic workflows

---

## Files

| File | Purpose |
|------|---------|
| [debugging_swarm.py](debugging_swarm.py) | Incident triage swarm: 4 agents collaborate to diagnose production issues |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the swarm
python3 debugging_swarm.py
```

**Try this:** "The payment service is returning 500 errors for about 25% of requests. Started around 30 minutes ago." - watch agents hand off autonomously based on what they discover.

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## The Problem

Graph workflows (Module 11) require knowing the execution order upfront. But many problems need adaptive collaboration:
- **Debugging** - you don't know which specialist to consult until you see initial findings
- **Investigation** - each discovery determines the next step
- **Collaborative tasks** - multiple experts building on each other's insights

**Solution:** Agent swarms - agents decide who to hand off to based on what they learn, enabling emergent workflows.

---

## Pattern: Agent Swarms

Build a team of specialized agents that hand off to each other autonomously.

**How it works:**
1. Create specialized agents with distinct expertise
2. Add agents to a Swarm with an entry point
3. Agents return handoff decisions based on their findings
4. Swarm engine routes control to the next agent
5. Process continues until a termination condition

**Implementation:**

```python
from strands import Agent
from strands.multiagent import Swarm
from strands import tool

# Mock tools (replace with real tools in production)
@tool
def check_application_logs(service_name: str, time_range: str = "last_hour") -> str:
    """Search application logs for errors and anomalies."""
    return f"[Log Analysis for {service_name}] ERROR: Connection timeout to database (5 occurrences)"

@tool
def check_metrics_dashboard(service_name: str, metric_type: str = "all") -> str:
    """Pull metrics from the monitoring dashboard."""
    return f"[Metrics] Error rate: 23% (baseline: 0.1%) - spike started at 14:31 UTC"

@tool
def check_recent_deployments(time_range: str = "last_24h") -> str:
    """Check recent deployments and infrastructure changes."""
    return f"[Recent Deployments] 14:28 UTC: payment-service v2.4.1 deployed (changed: connection pool config)"

# Create specialized agents
triage = Agent(
    name="triage",
    system_prompt="""You are the incident triage agent. When a production issue is reported,
    do an initial assessment and hand off to the most relevant specialist.
    If it sounds like an application error, hand off to log_analyst.
    If it sounds like a performance issue, hand off to metrics_analyst.
    If it sounds like a deployment issue, hand off to deployment_reviewer.""",
)

log_analyst = Agent(
    name="log_analyst",
    system_prompt="""You analyze application logs to identify root causes.
    Use check_application_logs to investigate.
    If you find evidence pointing to infrastructure or deployment issues, hand off to the relevant specialist.
    If you find the root cause, provide a clear summary and resolution recommendation.""",
    tools=[check_application_logs],
)

metrics_analyst = Agent(
    name="metrics_analyst",
    system_prompt="""You analyze system metrics to identify performance issues.
    Use check_metrics_dashboard to investigate.
    If metrics point to a recent change, hand off to deployment_reviewer.
    If metrics point to application errors, hand off to log_analyst.
    If you identify the root cause, provide a clear summary.""",
    tools=[check_metrics_dashboard],
)

deployment_reviewer = Agent(
    name="deployment_reviewer",
    system_prompt="""You review recent deployments to find what caused an incident.
    Use check_recent_deployments to investigate.
    If you find the problematic change, provide the root cause and rollback recommendation.
    If the issue isn't deployment-related, hand off to the appropriate specialist.""",
    tools=[check_recent_deployments],
)

# Create the swarm
debugging_swarm = Swarm(
    [triage, log_analyst, metrics_analyst, deployment_reviewer],
    entry_point=triage,
    max_handoffs=10,
    max_iterations=10,
    execution_timeout=300.0,
    node_timeout=120.0,
    repetitive_handoff_detection_window=6,
    repetitive_handoff_min_unique_agents=2,
)

# Execute
result = debugging_swarm(
    "The payment service is returning 500 errors for about 25% of requests. Started around 30 minutes ago."
)

print(f"Status: {result.status}")
print(f"Path: {' → '.join(n.node_id for n in result.node_history)}")
```

**Example execution flow (emergent, not predefined):**
1. `triage` assesses: "sounds like an error, check logs" → hands off to `log_analyst`
2. `log_analyst` finds database connection timeouts → hands off to `deployment_reviewer`
3. `deployment_reviewer` finds recent connection pool config change → provides diagnosis and rollback recommendation

**Trade-offs:**
- ✅ Adaptive - flow emerges based on discoveries
- ✅ Context-aware - agents decide next steps based on findings
- ✅ Flexible - handles unknown problem structures
- ✅ Natural - mirrors how human teams collaborate
- ❌ Non-deterministic - same input may follow different paths
- ❌ Harder to debug - execution path varies
- ❌ Needs safety bounds - can loop infinitely without limits

**When to use:**
- Investigations - next step depends on what you find
- Debugging - need to consult different specialists based on clues
- Collaborative problem-solving - multiple experts building on each other's work
- Unknown structure - can't predefine the execution order

---

## Comparison Table

| Feature | Swarms | Sequential (Delegation) | Graph Workflows |
|---------|--------|------------------------|-----------------|
| **Execution order** | Emergent (agents decide) | Sequential (orchestrator calls one at a time) | Deterministic (predefined) |
| **Parallel execution** | No (one agent at a time) | No | Yes (automatic) |
| **Flexibility** | High (adaptive) | High (orchestrator adapts) | Low (fixed structure) |
| **Context sharing** | Yes (cumulative across handoffs) | No (each specialist gets only their input) | Yes (via node outputs) |
| **Debugging** | Hard (non-deterministic) | Moderate | Easy (traceable) |
| **Safety concerns** | Loops, repetitive handoffs | None | Cycles (must be acyclic) |
| **Best for** | Investigations, debugging, adaptive tasks | Dynamic delegation with central control | Pipelines, workflows, parallel tasks |

---

## Safety Bounds

Swarms need limits to prevent infinite loops and runaway execution:

```python
debugging_swarm = Swarm(
    agents,
    entry_point=triage,
    max_handoffs=10,                           # Max 10 agent transitions
    max_iterations=10,                         # Max 10 total agent turns
    execution_timeout=300.0,                   # Hard 300-second limit
    node_timeout=120.0,                        # Per-agent 120-second limit
    repetitive_handoff_detection_window=6,     # Check last 6 handoffs for loops
    repetitive_handoff_min_unique_agents=2,    # Min 2 unique agents in window to continue
)
```

**Key parameters:**
- `max_handoffs` - limits number of agent transitions (handoffs between agents)
- `max_iterations` - limits total agent turns (including repeated agents)
- `execution_timeout` - hard time limit for entire swarm
- `node_timeout` - per-agent time limit
- `repetitive_handoff_detection_window` - checks last N handoffs for loops
- `repetitive_handoff_min_unique_agents` - halts if too few unique agents in window (prevents A ↔ B loops)

**When swarm halts:**
- Any limit exceeded → `result.status = TIMEOUT`
- Agent raises exception → `result.status = FAILED`
- Agent decides to terminate (no handoff) → `result.status = SUCCESS`

---

## Context Sharing

Agents in a swarm share context across handoffs:

```python
# Triage agent output becomes context for log_analyst
triage → log_analyst

# Log_analyst output + triage output become context for deployment_reviewer
log_analyst → deployment_reviewer

# Each agent builds on ALL previous discoveries
```

**Context accumulates:**
- Each agent receives all previous agent outputs as context
- Agents can reference earlier findings in their analysis
- Final agent has access to the full conversation history

**Accessing handoff history:**

```python
result = debugging_swarm("Incident description")
print(result.node_history)  # List of all agents executed, in order
print(f"Path: {' → '.join(n.node_id for n in result.node_history)}")
```

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Swarm loops infinitely | No termination condition | Set lower `max_handoffs` or improve agent prompts to decide when to stop |
| Agents hand off repeatedly (A ↔ B) | Poor handoff logic | Increase `repetitive_handoff_min_unique_agents` or refine agent prompts |
| Swarm times out | Complex tasks, slow tools | Increase `execution_timeout` or optimize tools |
| Agent never hands off | Missing handoff instruction | Agents must explicitly state who to hand off to in system prompt |
| Wrong agent called | Unclear handoff criteria | Refine agent prompts with clearer routing rules |

---

## Best Practices

1. **Clear handoff criteria** - agent prompts should specify when to hand off and to whom
2. **Termination conditions** - at least one agent should be able to provide final answer (no handoff)
3. **Set conservative limits** - start with lower `max_handoffs` and increase if needed
4. **Log execution paths** - print `node_history` to understand swarm behavior
5. **Use descriptive agent names** - `log_analyst` not `agent_2`
6. **Monitor loops** - check for repetitive handoffs in `node_history`

---

## Next Steps

Continue to [Module 13: Evaluations](../13-evaluations/README.md) to learn how to test and validate agent systems with output evaluators, trajectory evaluators, and custom metrics.

---

## Resources

- [Strands Multi-Agent Documentation](https://strandsagents.com/latest/multi-agent/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Agent Swarms API Reference](https://strandsagents.com/latest/api/swarms/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**When should I use agent swarms instead of sequential execution?**

Use swarms when you don't know the execution order upfront and agents need to decide collaboratively who to involve next. Example: debugging where the triage agent might route to logs, metrics, or deployments depending on symptoms. Use sequential execution (Module 10 delegation) when you have a central orchestrator that knows who to call. Swarms are peer-to-peer; delegation is hub-and-spoke.

**How do I prevent duplicate work across swarm agents?**

Agents share cumulative context - each agent sees all previous outputs. Design agent prompts to check what earlier agents already discovered before repeating work. Example: "Before checking logs, review if previous agents already found log evidence." Alternatively, use specialized agents with non-overlapping tool sets to enforce separation.

**Can swarm agents communicate with each other during execution?**

Not directly. Agents communicate via handoffs - one agent completes, then hands control to the next. The receiving agent gets all previous outputs as context but doesn't "talk to" earlier agents. This is sequential collaboration, not concurrent messaging. For concurrent work, use graph workflows (Module 11) with parallel nodes.

**How do I aggregate conflicting results from swarm agents?**

Designate a final "synthesizer" agent that reviews all previous outputs and produces a unified conclusion. Example: after specialists investigate, a summary agent receives all findings and produces the final diagnosis. Alternatively, use voting - if multiple agents reach different conclusions, have a tie-breaker agent or use majority logic.

**What's the optimal swarm size for a given task?**

Start small (3-5 agents) and grow as needed. More agents = more flexibility but higher complexity and cost. For most tasks, 3-4 specialized agents suffice. If you find agents repeatedly handing off to the same specialist, that specialist might be doing too much - split it into sub-specialists. Monitor `max_handoffs` - if you're consistently hitting the limit, you may have too many agents or poor routing logic.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
