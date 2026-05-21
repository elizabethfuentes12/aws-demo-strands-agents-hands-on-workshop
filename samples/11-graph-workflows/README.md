# Module 11: Graph Workflows

Deterministic multi-agent workflows - explicit node and edge definitions guarantee execution order and enable parallel processing.

![Graph workflow execution showing research agent fanning out to analysis and summarization agents in parallel before converging to report writer](images/graph-workflow-flow.svg)

---

## What You'll Learn

- **Graph structure** - Nodes (agents/tasks) connected by edges (execution order)
- **Deterministic execution** - Predefined flow vs dynamic delegation
- **Parallel fan-out** - Multiple agents execute simultaneously
- **State management** - How data flows between graph nodes
- **GraphBuilder API** - add_node, add_edge, conditional routing
- **Execution control** - Timeouts, node dependencies, merge points

---

## Files

| File | Purpose |
|------|---------|
| [basic_graph.py](basic_graph.py) | Graph workflow: research → (analysis + summarize) → report |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the graph workflow
python3 basic_graph.py
```

**Try this:** "Research the impact of AI on healthcare" - watch the graph execute research, then fan out to analysis and summarization in parallel, then converge to the final report.

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## The Problem

Agent delegation (Module 10) is dynamic - the orchestrator decides who to call and when. This flexibility comes with unpredictability:
- Execution order varies between runs
- No guarantee of parallel execution
- Hard to debug non-deterministic flows
- Difficult to visualize agent interactions

**Solution:** Graph workflows - define the execution order upfront for predictable, parallelizable multi-agent systems.

---

## Pattern: Graph Workflows

Build a directed graph where nodes are agents and edges are execution order.

**How it works:**
1. Create specialized agents (nodes)
2. Add agents to GraphBuilder with unique IDs
3. Define edges (dependencies) between nodes
4. Build and execute the graph
5. Graph engine handles execution order and parallelization

**Implementation:**

```python
from strands import Agent
from strands.multiagent import GraphBuilder
from strands_tools import http_request

# Step 1: Create specialized agents
researcher = Agent(
    name="researcher",
    system_prompt="You are a research specialist. Gather comprehensive information from the web.",
    tools=[http_request],
)

analyst = Agent(
    name="analyst",
    system_prompt="You are a data analyst. Identify patterns, trends, and key insights from the research provided.",
)

summarizer = Agent(
    name="summarizer",
    system_prompt="You are a summarizer. Condense raw research into concise key points and takeaways.",
)

report_writer = Agent(
    name="report_writer",
    system_prompt="You synthesize analysis and summaries into a clear, well-structured final report.",
)

# Step 2 & 3: Build the graph
builder = GraphBuilder()
builder.add_node(researcher, "research")
builder.add_node(analyst, "analysis")
builder.add_node(summarizer, "summarize")
builder.add_node(report_writer, "report")

# Define execution flow (edges)
builder.add_edge("research", "analysis")    # research → analysis
builder.add_edge("research", "summarize")   # research → summarize (parallel)
builder.add_edge("analysis", "report")      # analysis → report
builder.add_edge("summarize", "report")     # summarize → report

builder.set_execution_timeout(600)

# Step 4 & 5: Execute
graph = builder.build()
result = graph("Research the impact of AI on healthcare")

print(f"Status: {result.status}")
print(f"Execution order: {[n.node_id for n in result.execution_order]}")
```

**Execution flow:**
1. `research` executes first (no incoming edges)
2. `analysis` and `summarize` execute **in parallel** (both depend only on research)
3. `report` executes last (waits for both analysis and summarize to complete)

**Trade-offs:**
- ✅ Deterministic - same input → same execution path
- ✅ Parallel execution - independent nodes run simultaneously
- ✅ Debuggable - execution order is explicit and traceable
- ✅ Visual - graph structure maps directly to diagrams
- ❌ Less flexible - can't adapt flow based on intermediate results (without conditional edges)
- ❌ More upfront design - must know the workflow structure in advance

**When to use:**
- Known execution order - the workflow is well-defined
- Parallel work - independent tasks can run simultaneously
- Predictable flows - same input should follow same path
- Complex pipelines - many agents with clear dependencies

---

## Comparison Table

| Feature | Graph Workflows | Agent Delegation | Single Agent |
|---------|----------------|------------------|--------------|
| **Execution order** | Deterministic (predefined) | Dynamic (orchestrator decides) | Sequential |
| **Parallel execution** | Yes (automatic for independent nodes) | No (sequential delegation) | No |
| **Debugging** | Easy (traceable flow) | Moderate (depends on orchestrator logic) | Easy |
| **Flexibility** | Low (fixed structure) | High (adaptive) | N/A |
| **Setup complexity** | Moderate (define nodes + edges) | Low (pass agents as tools) | Minimal |
| **Best for** | Pipelines, workflows, parallel tasks | Adaptive problems, dynamic routing | Simple tasks |

---

## State Management

Data flows through the graph as execution context:

```python
# Each node receives output from its parent nodes
builder.add_edge("research", "analysis")  # analysis receives research output
builder.add_edge("analysis", "report")    # report receives analysis output

# Nodes with multiple parents receive all parent outputs
builder.add_edge("analysis", "report")
builder.add_edge("summarize", "report")   # report receives BOTH analysis + summarize outputs
```

**State is shared sequentially:**
- Each node's output becomes input for its children
- Merge nodes (multiple parents) receive all parent outputs
- No shared memory - nodes communicate via outputs only

**Accessing execution history:**

```python
result = graph("Research prompt")
print(result.status)                    # SUCCESS, FAILED, TIMEOUT
print(result.execution_order)           # List of nodes in execution order
print(result.node_history)              # Detailed history including outputs
```

---

## Parallel Execution

Nodes with no dependencies execute in parallel:

```python
# Both analysis and summarize depend ONLY on research
builder.add_edge("research", "analysis")
builder.add_edge("research", "summarize")

# They run in parallel after research completes
```

**Parallelization rules:**
- Nodes with the same set of satisfied dependencies run in parallel
- Graph engine automatically identifies parallelizable nodes
- Parent nodes must complete before children start
- No manual threading required

**Merge points:**

```python
# Report waits for BOTH analysis and summarize to complete
builder.add_edge("analysis", "report")
builder.add_edge("summarize", "report")
```

---

## Execution Control

```python
builder.set_execution_timeout(600)         # Max 600 seconds for entire graph
builder.set_node_timeout("research", 120)  # Max 120 seconds for research node
```

**Timeouts:**
- `execution_timeout` - hard limit for entire graph
- `node_timeout` - per-node time limit
- Graph halts if timeout exceeded

**Result status:**
- `SUCCESS` - all nodes completed
- `FAILED` - a node raised an exception
- `TIMEOUT` - execution_timeout exceeded

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Nodes don't run in parallel | Incorrect edge dependencies | Check edges - parallel nodes should have no inter-dependencies |
| Graph hangs | Circular dependency (cycle) | Graphs must be acyclic - remove circular edges |
| Execution timeout | Complex tasks, slow models | Increase `execution_timeout` or use faster models |
| Node fails silently | No error handling | Check `result.status` and `result.node_history` for failure details |
| Merge node missing data | Parent node failed | Check parent node outputs in `result.node_history` |

---

## Best Practices

1. **Keep graphs acyclic** - no circular dependencies (A → B → C → A is invalid)
2. **Use meaningful node IDs** - `"research"` not `"node1"`
3. **Design for parallelization** - identify independent tasks that can run simultaneously
4. **Set appropriate timeouts** - balance between patience and responsiveness
5. **Log execution order** - print `result.execution_order` to verify expected flow

---

## Next Steps

Continue to [Module 12: Agent Swarms](../12-agent-swarms/README.md) to learn how to build dynamic multi-agent systems where agents autonomously hand off to each other without predefined execution order.

---

## Resources

- [Strands Multi-Agent Documentation](https://strandsagents.com/latest/multi-agent/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Graph Workflows API Reference](https://strandsagents.com/latest/api/graph-workflows/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**When should I use graph workflows instead of agent delegation?**

Use graph workflows when you know the execution order in advance and want deterministic, parallelizable flows. Use agent delegation (Module 10) when the orchestrator needs to decide dynamically who to call based on intermediate results. Graphs are ideal for pipelines (research → analyze → report), while delegation is better for adaptive problem-solving where the next step depends on what you discover.

**How do I handle loops and cycles in graphs?**

Graphs must be acyclic (no cycles). If you need loops, implement them as conditional edges with a termination condition. Example: add a decision node that either continues to the next iteration or exits. The graph engine will execute the chosen path. For true iterative loops, consider using a single agent with a loop in its logic, or use swarms (Module 12) where agents can hand off to each other repeatedly.

**Can graph nodes use different models or tools?**

Yes. Each node is an independent agent with its own model, tools, and system prompt. Example: use a cheap model (Haiku) for simple nodes and an expensive model (Sonnet) for complex nodes. Nodes can also have different tool sets - the research node uses `http_request`, while the report node uses no tools (pure synthesis). This is a key advantage of graphs over single-agent systems.

**How is state shared across graph nodes?**

State flows sequentially via node outputs. Each node receives the outputs of its parent nodes as context. There is no global shared memory. If a node has multiple parents (e.g., report node receiving from both analysis and summarize), it receives all parent outputs. To access intermediate outputs programmatically, inspect `result.node_history` after execution.

**What happens if a node fails during graph execution?**

If a node raises an exception, the graph halts immediately and `result.status` is set to `FAILED`. Child nodes (nodes depending on the failed node) do not execute. Inspect `result.node_history` to see which node failed and why. To handle failures gracefully, wrap agent logic in try/except blocks and return error messages as outputs, allowing the graph to continue with degraded results.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
