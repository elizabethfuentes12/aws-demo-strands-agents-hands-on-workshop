# Module 13: Evaluations

Testing non-deterministic agent systems - LLM-as-judge for output quality, trajectory validation for tool usage, and custom evaluators for deterministic checks.

![Evaluation pipeline showing test cases flowing through agent execution, then evaluated by multiple metrics (output, trajectory, custom) before scoring and pass/fail decision](images/evaluation-pipeline-flow.svg)

---

## What You'll Learn

- **Why agent evaluation matters** - Non-deterministic outputs require systematic testing
- **OutputEvaluator** - LLM-as-judge with custom rubrics for response quality
- **TrajectoryEvaluator** - Validates tool usage patterns and execution order
- **Custom evaluators** - Deterministic checks (regex, structure, deterministic logic)
- **Test case design** - Building representative test suites for agent systems
- **Regression testing** - Preventing performance degradation over time
- **CI/CD integration** - Automated evaluation in deployment pipelines

---

## Files

| File | Purpose |
|------|---------|
| [basic_eval.py](basic_eval.py) | Simple LLM-as-judge evaluation with custom rubric |
| [trajectory_eval.py](trajectory_eval.py) | Tool usage validation - correct order and parameters |
| [custom_evaluator.py](custom_evaluator.py) | Deterministic checks with pure Python logic |
| [customer_service_eval.py](customer_service_eval.py) | End-to-end evaluation of customer service agent |
| [customer_service_tools.py](customer_service_tools.py) | Mock tools for customer service domain |
| [steering_handlers.py](steering_handlers.py) | Refund workflow and tone guardrails |
| [skills/](skills/) | Skill definitions for customer service workflows |

---

## Quick Start

```bash
# Install dependencies (includes strands-agents-evals)
pip install -r requirements.txt

# Run basic evaluation
python3 basic_eval.py

# Run trajectory evaluation
python3 trajectory_eval.py

# Run custom evaluator
python3 custom_evaluator.py

# Run comprehensive customer service evaluation
python3 customer_service_eval.py
```

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock) OR API keys for other model providers.

---

## The Problem

Traditional testing assumes deterministic outputs - same input → same output. But LLM-based agents are non-deterministic:
- Same prompt can produce different responses
- Can't use simple assertions (`assert output == "expected"`)
- Tool usage order may vary
- Need to evaluate quality, not exact match

**Solution:** Multi-faceted evaluation - combine LLM-as-judge (output quality), trajectory validation (tool usage), and custom checks (deterministic properties).

---

## Pattern 1: OutputEvaluator (LLM-as-judge)

Use an LLM to judge output quality based on a rubric.

**How it works:**
1. Define test cases (input + expected output)
2. Write evaluation rubric (scoring criteria)
3. Run agent on test cases
4. LLM evaluator scores outputs against rubric

**Implementation:**

```python
from strands import Agent
from strands_evals import Case, Experiment
from strands_evals.evaluators import OutputEvaluator

def get_response(case: Case) -> str:
    agent = Agent(callback_handler=None)  # Silent execution
    return str(agent(case.input))

# Define test cases
cases = [
    Case(
        name="capital",
        input="What is the capital of France?",
        expected_output="Paris",
    ),
    Case(
        name="math",
        input="What is 15% of 200?",
        expected_output="30",
    ),
]

# Define rubric
evaluator = OutputEvaluator(
    rubric="""
    Score 1.0 if the response is accurate and complete.
    Score 0.5 if partially correct or missing key details.
    Score 0.0 if incorrect or irrelevant.
    """,
)

# Run evaluation
experiment = Experiment(cases=cases, evaluators=[evaluator])
reports = experiment.run_evaluations(get_response)
reports[0].run_display()
```

**Trade-offs:**
- ✅ Flexible - handles nuanced quality metrics
- ✅ Natural - evaluates like a human would
- ❌ Non-deterministic - scores may vary between runs
- ❌ Costly - LLM call per evaluation
- ❌ Slower - depends on LLM latency

**When to use:**
- Output quality - is the response helpful, accurate, professional?
- Semantic evaluation - does the response convey the right meaning?
- Subjective criteria - tone, clarity, completeness

---

## Pattern 2: TrajectoryEvaluator (Tool Usage Validation)

Validate that the agent called the right tools in the right order.

**How it works:**
1. Define test cases with expected tool call sequence
2. Capture agent's actual tool call trajectory
3. Compare actual vs expected tool usage
4. Score based on correctness of workflow execution

**Implementation:**

```python
from strands import Agent, tool
from strands_evals import Case, Experiment, TaskOutput
from strands_evals.evaluators import TrajectoryEvaluator
from strands_evals.extractors import tools_use_extractor

@tool
def lookup_customer(customer_id: str) -> str:
    """Look up customer information."""
    return f"Customer {customer_id}: Alice Smith, email: alice@example.com"

@tool
def process_refund(customer_id: str, order_id: str, amount: float) -> str:
    """Process a refund for a customer order."""
    return f"Refund processed: ${amount} for order {order_id}"

def get_response(case: Case) -> TaskOutput:
    agent = Agent(
        tools=[lookup_customer, process_refund],
        callback_handler=None,
    )
    response = agent(case.input)
    
    # Extract tool call trajectory
    trajectory = tools_use_extractor.extract_agent_tools_used_from_messages(agent.messages)
    
    return TaskOutput(output=str(response), trajectory=trajectory)

# Define trajectory rubric
trajectory_evaluator = TrajectoryEvaluator(
    rubric="""
    For refund requests, the correct workflow is:
    1. lookup_customer must be called first to verify the customer
    2. process_refund is called with correct order and amount
    
    Score 1.0 if the tool sequence matches expected trajectory.
    Score 0.5 if tools are used but in wrong order or with wrong parameters.
    Score 0.0 if critical expected steps are missing.
    """,
    include_inputs=True,
)

# Define test cases with expected tool sequences
cases = [
    Case(
        name="refund-workflow",
        input="I'm customer C-1001. Please refund my order ORD-5521 for $50.",
        expected_output="Refund processed for $50.",
        expected_trajectory=["lookup_customer", "process_refund"],
    ),
]

experiment = Experiment(cases=cases, evaluators=[trajectory_evaluator])
reports = experiment.run_evaluations(get_response)
reports[0].run_display()
```

**Trade-offs:**
- ✅ Validates process - checks the "how", not just the "what"
- ✅ Catches shortcuts - detects when agent skips required steps
- ✅ Regression testing - ensures workflow stays correct over time
- ❌ Requires trajectory extraction - more setup than output evaluation
- ❌ Brittle - may need updates if workflow legitimately changes

**When to use:**
- Workflow validation - ensure agent follows required process
- Compliance - verify required steps are taken (e.g., customer verification before refund)
- Tool debugging - check if agent is using tools correctly

---

## Pattern 3: Custom Evaluator (Deterministic Checks)

Pure Python logic for deterministic properties.

**How it works:**
1. Define evaluator function that checks specific property
2. Run agent on test cases
3. Apply deterministic checks (regex, structure, logic)

**Implementation:**

```python
from strands_evals import Case, Experiment
from strands_evals.evaluators import Evaluator

class TrackingNumberEvaluator(Evaluator):
    """Check if response contains a valid tracking number."""
    
    def evaluate(self, case: Case, output: str) -> float:
        import re
        # Check for tracking number format: 2 letters + 10 digits
        pattern = r'\b[A-Z]{2}\d{10}\b'
        if re.search(pattern, output):
            return 1.0
        return 0.0

cases = [
    Case(
        name="order-status",
        input="Where is my order?",
        expected_output="Your order is shipped. Tracking: AB1234567890",
    ),
]

evaluator = TrackingNumberEvaluator()
experiment = Experiment(cases=cases, evaluators=[evaluator])
reports = experiment.run_evaluations(get_response)
reports[0].run_display()
```

**Trade-offs:**
- ✅ Fast - no LLM call required
- ✅ Deterministic - same output → same score
- ✅ Free - no evaluation cost
- ❌ Limited scope - only checks properties you explicitly code
- ❌ Brittle - may need updates if output format changes

**When to use:**
- Format validation - does response include required fields?
- Structure checks - is the output valid JSON/CSV/etc?
- Deterministic properties - does response contain specific keywords, patterns, or values?

---

## Comparison Table

| Evaluation Type | Cost | Speed | Deterministic | Use Case |
|----------------|------|-------|---------------|----------|
| **OutputEvaluator** | High (LLM call) | Slow | No | Output quality, semantic correctness, subjective criteria |
| **TrajectoryEvaluator** | High (LLM call) | Slow | No | Tool usage, workflow validation, compliance |
| **Custom Evaluator** | Free | Fast | Yes | Format checks, structure validation, deterministic properties |

**Combine all three for comprehensive coverage:**
- OutputEvaluator - Is the response good?
- TrajectoryEvaluator - Did the agent follow the right process?
- Custom Evaluator - Does the response have required properties?

---

## Test Case Design

Good test cases cover:

1. **Happy path** - typical successful scenarios
2. **Edge cases** - boundary conditions, unusual inputs
3. **Error handling** - missing data, invalid inputs
4. **Workflow variations** - different valid paths through the system

**Example test suite for customer service agent:**

```python
cases = [
    # Happy path
    Case(name="refund-full-workflow", input="Process refund for order ORD-5521", ...),
    
    # Edge case: missing customer ID
    Case(name="missing-customer-id", input="I want a refund", expected_trajectory=[]),
    
    # Error handling: invalid order
    Case(name="invalid-order", input="Refund order XYZ-999", ...),
    
    # Workflow variation: order status (no refund)
    Case(name="order-status-check", input="Where is my order?", ...),
]
```

---

## Regression Testing

Run evaluations in CI/CD to catch performance degradation:

```bash
# Run evaluations in CI
python3 customer_service_eval.py > eval_results.txt

# Check if all evaluations passed
if grep -q "FAILED" eval_results.txt; then
  echo "Evaluation failed"
  exit 1
fi
```

**Key metrics to track:**
- Average score across all test cases
- Percentage of test cases passing (score ≥ threshold)
- Trajectory correctness rate
- Execution time

**When to re-run evaluations:**
- Before merging code changes
- After updating agent prompts
- After changing tools or tool signatures
- After updating model versions

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Evaluation scores vary widely between runs | Non-deterministic LLM evaluation | Run evaluations multiple times and average scores, or use stricter rubrics |
| All evaluations fail | Agent not configured correctly | Test agent manually first to ensure it works |
| Trajectory evaluation fails on correct behavior | Skills tool calls not ignored | Update rubric to ignore supplementary tool calls (see customer_service_eval.py example) |
| Custom evaluator too strict | Brittle regex or logic | Relax checks to allow valid variations |
| Evaluations too slow | Too many LLM calls | Reduce test case count or use custom evaluators where possible |

---

## Best Practices

1. **Start with custom evaluators** - fast and free for deterministic properties
2. **Add trajectory evaluation for workflows** - ensures agent follows required process
3. **Use OutputEvaluator for quality** - when semantic correctness matters
4. **Run evaluations in CI** - catch regressions before deployment
5. **Track metrics over time** - monitor performance trends
6. **Test edge cases** - not just happy paths
7. **Keep test cases representative** - reflect real user interactions

---

## Next Steps

You've completed the full course! Review the multi-agent patterns in [Module 10: Agent Delegation](../10-agent-delegation/README.md), [Module 11: Graph Workflows](../11-graph-workflows/README.md), and [Module 12: Agent Swarms](../12-agent-swarms/README.md) to apply what you've learned about evaluating these different architectures.

---

## Resources

- [Strands Evaluations Documentation](https://strandsagents.com/latest/evaluations/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Strands Evals Package](https://pypi.org/project/strands-agents-evals/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**How do I test non-deterministic agent outputs?**

Use OutputEvaluator with an LLM-as-judge to score output quality rather than checking exact matches. Define rubrics that capture what makes a "good" response (accurate, complete, professional) and let the LLM judge whether outputs meet those criteria. Run evaluations multiple times to account for variance, and track average scores over time to detect meaningful changes.

**What metrics matter most for production agent evaluation?**

Focus on: (1) Trajectory correctness - are required steps taken? (2) Output quality score - is the response good enough? (3) Error rate - what % of test cases fail completely? (4) Execution time - does the agent respond within acceptable latency? Track these metrics in CI/CD and set thresholds for each (e.g., trajectory correctness ≥ 95%, quality score ≥ 0.8).

**Can I use LLM-as-judge for agent evaluation?**

Yes. OutputEvaluator and TrajectoryEvaluator use LLM-as-judge under the hood. The key is writing clear rubrics that define scoring criteria. LLM-as-judge is effective for semantic evaluation (quality, correctness, tone) but less reliable for exact format checks - use custom evaluators for those. Be aware that LLM-as-judge scores may vary between runs; average multiple runs for stability.

**How do I prevent test case overfitting?**

Regularly add new test cases based on production traffic and edge cases users discover. Don't tune agent prompts solely to pass existing tests - that leads to overfitting. Instead, treat test cases as a growing suite that reflects real usage. If a test case becomes irrelevant (workflow changes legitimately), update or remove it rather than forcing the agent to pass outdated tests.

**How often should I run agent evaluations in CI/CD?**

Run evaluations on every PR that touches agent logic, prompts, tools, or models. For large test suites, run a fast subset on every PR and the full suite nightly. Track evaluation time - if evaluations take too long, split into critical (always run) and comprehensive (nightly) suites. Failing evaluations should block deployment unless explicitly overridden with justification.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
