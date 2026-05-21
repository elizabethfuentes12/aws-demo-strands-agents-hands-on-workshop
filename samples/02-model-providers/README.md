# Module 2: Model Providers

Swap between Amazon Bedrock, Anthropic, OpenAI, and Ollama without changing agent code.

![Model-agnostic architecture showing Agent connecting to Bedrock, Anthropic, OpenAI, and Ollama](images/model-providers-flow.svg)

---

## What You'll Learn

- **Provider flexibility** - Change model providers by swapping one parameter
- **Provider comparison** - Understand tradeoffs between Bedrock, Anthropic, OpenAI, Ollama
- **Configuration** - Set up credentials and parameters for each provider
- **Cost optimization** - Choose the right provider for your use case

---

## Files

| File | Purpose |
|------|---------|
| [model_providers.py](model_providers.py) | Example using all 4 providers |
| [module-02-model-providers.ipynb](module-02-model-providers.ipynb) | Interactive Jupyter notebook with explanations |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up credentials (choose one or more):
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-west-2

# OR
export ANTHROPIC_API_KEY=your_key

# OR
export OPENAI_API_KEY=your_key

# OR (local, no credentials needed)
brew install ollama
ollama serve
ollama pull llama3.1

# Run the example
python3 model_providers.py
```

---

## How It Works

Strands is **model-agnostic**. The same agent code works with any provider - only the `model=` parameter changes.

### Example: Bedrock (AWS)

```python
from strands import Agent
from strands.models import BedrockModel

bedrock = BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    temperature=0.3,
    top_p=0.8,
)

agent = Agent(model=bedrock)
agent("What is the capital of France?")
```

### Example: OpenAI

```python
from strands.models.openai import OpenAIModel

openai_model = OpenAIModel(
    client_args={"api_key": os.environ["OPENAI_API_KEY"]},
    model_id="gpt-4o",
    params={"max_tokens": 1000, "temperature": 0.7},
)

agent = Agent(model=openai_model)
agent("What is the capital of France?")
```

**That's it.** Same agent code, different provider.

---

## Provider Comparison

| Provider | Pros | Cons | Best For |
|----------|------|------|----------|
| **Amazon Bedrock** | AWS integration, enterprise features, multiple models | Requires AWS account | Production AWS workloads |
| **Anthropic Direct** | Latest Claude models first, simple API | No AWS integration | Cutting-edge Claude features |
| **OpenAI** | GPT-4 access, wide ecosystem | Different API style | Existing OpenAI users |
| **Ollama** | Free, private, local | Lower quality, needs GPU | Development, privacy-sensitive |

---

## Configuration Options

### Amazon Bedrock

```python
BedrockModel(
    model_id="us.anthropic.claude-sonnet-4-20250514-v1:0",
    temperature=0.3,      # Lower = more deterministic (0.0-1.0)
    top_p=0.8,           # Nucleus sampling (0.0-1.0)
    max_tokens=4096,     # Maximum response length
    region_name="us-west-2"  # AWS region
)
```

**Available models:**
- `claude-sonnet-4` - Balanced performance
- `claude-opus-4` - Most capable
- `claude-haiku-4` - Fastest, cheapest

### Anthropic Direct

```python
AnthropicModel(
    client_args={"api_key": os.environ["ANTHROPIC_API_KEY"]},
    model_id="claude-sonnet-4-20250514",
    max_tokens=1024,
    params={"temperature": 0.7}
)
```

**When to use:** Need latest Claude models immediately, outside AWS regions.

### OpenAI

```python
OpenAIModel(
    client_args={"api_key": os.environ["OPENAI_API_KEY"]},
    model_id="gpt-4o",
    params={"max_tokens": 1000, "temperature": 0.7}
)
```

**Available models:** `gpt-4o`, `gpt-4`, `o1-preview`, `gpt-3.5-turbo`

### Ollama (Local)

```python
OllamaModel(
    host="http://localhost:11434",
    model_id="llama3.1:latest"
)
```

**When to use:** Complete data privacy (local-only), no API costs, offline development.

**Popular models:** `llama3.1`, `gemma2`, `mistral`, `phi3`

---

## Cost Comparison

Approximate pricing as of 2026:

| Provider | Model | Input (per 1M tokens) | Output (per 1M tokens) |
|----------|-------|----------------------|------------------------|
| Bedrock | Claude Sonnet 4 | $3 | $15 |
| Anthropic | Claude Sonnet 4 | $3 | $15 |
| OpenAI | GPT-4o | $2.50 | $10 |
| Ollama | Llama 3.1 | **Free** | **Free** |

**Cost optimization tip:** Use Ollama for development, Bedrock/Anthropic/OpenAI for production.

---

## Key Concepts

### Model-Agnostic Design

Your agent code stays identical across providers. Only the model initialization changes:

```python
# Same agent code works with any provider
agent = Agent(model=your_chosen_model)
agent("Your prompt here")
```

This means:
- **No vendor lock-in** - Switch providers anytime
- **Easy testing** - Compare models without code changes
- **Flexibility** - Use different providers for different environments

### Provider Selection Criteria

**Choose Bedrock when:**
- ✅ You're building production workloads on AWS
- ✅ You need AWS IAM, VPC, CloudWatch integration
- ✅ You want enterprise features (CloudTrail, AWS support)

**Choose Anthropic Direct when:**
- ✅ You need the latest Claude models immediately
- ✅ You're outside AWS or prefer simpler billing
- ✅ You want direct access to Anthropic features

**Choose OpenAI when:**
- ✅ You need GPT-4 or o1-preview models
- ✅ You have existing OpenAI infrastructure
- ✅ You want the widest ecosystem support

**Choose Ollama when:**
- ✅ You need complete data privacy (local-only)
- ✅ You want to avoid API costs
- ✅ You're developing without internet access
- ❌ You don't need the highest quality responses
- ❌ You don't have GPU resources

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `No AWS credentials found` | Run `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` |
| `ANTHROPIC_API_KEY not set` | `export ANTHROPIC_API_KEY=your_key` |
| `OPENAI_API_KEY not set` | `export OPENAI_API_KEY=your_key` |
| `Connection refused (Ollama)` | Start Ollama: `ollama serve` |
| `Model not found (Ollama)` | Pull model: `ollama pull llama3.1` |
| `Rate limit exceeded` | Switch providers or increase limits with provider support |

---

## Next Steps

Continue to [Module 3: MCP Tools](../03-mcp-tools/README.md) to learn how to connect agents to external tool servers using the Model Context Protocol.

---

## Resources

- [Strands Model Providers Docs](https://strandsagents.com/docs/models?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Amazon Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Anthropic Pricing](https://www.anthropic.com/pricing?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [OpenAI Pricing](https://openai.com/pricing)
- [Ollama Models](https://ollama.ai/library)

## FAQ

**Why use Bedrock instead of calling Anthropic directly?**

Bedrock provides AWS integration (IAM, CloudWatch, guardrails) and access to multiple model families (Claude, Llama, Titan) through one API. Anthropic Direct gives you the latest Claude models immediately without waiting for Bedrock updates.

**Can I switch providers mid-project?**

Yes. Strands is model-agnostic. Just swap the model class (`BedrockModel` → `OpenAIModel`) and update credentials. Your agent code stays identical.

**Does Ollama work offline?**

Yes. Ollama runs models locally without internet. Perfect for development, testing, or air-gapped environments.

**Which provider has the lowest latency?**

Anthropic Direct typically has lowest latency (direct connection, latest infrastructure). Bedrock adds ~50-100ms overhead but provides AWS integration. Ollama is fastest for small models but slower for large ones.

**How do I choose between providers?**

Use Bedrock for AWS integration and compliance. Use Anthropic Direct for latest models and lowest latency. Use OpenAI if you need GPT-4. Use Ollama for local development or cost control.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
