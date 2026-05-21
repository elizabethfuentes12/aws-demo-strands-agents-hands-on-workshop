# Module 9: Session Managers

Persist conversation history and agent state across application restarts - save to local filesystem or S3 for production.

![Session persistence flow showing local file storage and S3 cloud storage strategies](images/session-persistence-flow.svg)

---

## What You'll Learn

- **Session persistence** - Save conversation history and restore it after restarts
- **File session manager** - Local filesystem storage for development
- **S3 session manager** - Cloud storage for production deployments
- **Session IDs** - How session identifiers control which conversation to restore
- **Automatic saving** - Sessions save after every agent turn
- **Cross-machine sharing** - Share sessions across multiple servers via S3

---

## Files

| File | Purpose |
|------|---------|
| [file_session_simple.py](file_session_simple.py) | File-based persistence: saves to `./sessions/` directory |
| [s3_session.py](s3_session.py) | S3-based persistence: saves to Amazon S3 bucket |
| [customer_service_tools.py](customer_service_tools.py) | Mock tools for customer service domain |
| [steering_handlers.py](steering_handlers.py) | Refund workflow and tone guardrails |
| [skills/](skills/) | Skill definitions for customer service workflows |

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run once, have a conversation, then exit
python3 file_session_simple.py

# Run again - conversation picks up where you left off
python3 file_session_simple.py

# S3 version (requires AWS credentials and S3 bucket)
python3 s3_session.py
```

**Try this:** Start a conversation, ask for customer details, exit, restart, and verify the agent remembers the previous conversation.

**Prerequisites:** Python 3.10+, AWS credentials (for Bedrock + S3 session manager).

---

## The Problem

Without session persistence, agents forget everything when the application restarts. Every conversation starts from zero. This breaks:
- Long customer support tickets spanning multiple sessions
- Multi-day projects where the agent needs context from yesterday
- Web applications where users close the browser and return later
- Production deployments where servers restart or scale up/down

---

## Strategy 1: File Session Manager (Local Dev)

Save conversations to local `.json` files. Great for development and single-server deployments.

**How it works:**
1. Set `session_id` (e.g., `"customer-session-001"`)
2. Specify `storage_dir` (e.g., `"./sessions"`)
3. Agent automatically saves conversation after every turn
4. On restart, agent loads conversation from file if it exists

**Implementation:**

```python
from strands.session.file_session_manager import FileSessionManager

session_manager = FileSessionManager(
    session_id="customer-session-001",  # Unique identifier for this conversation
    storage_dir="./sessions",           # Where to save JSON files
)

agent = Agent(
    tools=[lookup_customer, get_order_history, process_refund],
    system_prompt=SYSTEM_PROMPT,
    conversation_manager=SlidingWindowConversationManager(window_size=20),
    session_manager=session_manager,
)

print(f"Restored messages: {len(agent.messages)}")  # Shows how many messages loaded
```

**What gets saved:**
- Complete conversation history (user messages, assistant responses, tool calls)
- Tool execution results
- Summarized history (if using `SummarizingConversationManager`)

**Storage format:**
- Files saved as `./sessions/{session_id}.json`
- JSON format: human-readable, easy to debug
- Automatically creates `storage_dir` if it doesn't exist

**Trade-offs:**
- ✅ Simple - no external dependencies
- ✅ Fast - local filesystem access
- ✅ Debuggable - inspect JSON files directly
- ❌ Single server only - can't share sessions across machines
- ❌ Lost on server crash - no redundancy

**When to use:**
- Development and testing
- Single-server deployments
- Low-traffic applications
- Prototypes and demos

---

## Strategy 2: S3 Session Manager (Production)

Save conversations to Amazon S3. Production-ready with redundancy and multi-server support.

**How it works:**
1. Set `session_id` (unique per user/conversation)
2. Configure S3 `bucket`, `prefix`, and `region_name`
3. Agent automatically saves to S3 after every turn
4. On restart, agent loads from S3 if session exists

**Implementation:**

```python
from strands.session.s3_session_manager import S3SessionManager

session_manager = S3SessionManager(
    session_id="user-456",              # Unique per user
    bucket="agent-sessions-bucket",     # Your S3 bucket name
    prefix="production/",               # Optional: organize sessions by environment
    region_name="us-east-1",           # AWS region
)

agent = Agent(session_manager=session_manager)
```

**What gets saved:**
- Same as file session manager (full conversation history)
- Stored as S3 object: `s3://{bucket}/{prefix}{session_id}.json`
- Uses AWS SDK (`boto3`) - inherits your AWS credentials and IAM permissions

**IAM permissions required:**
```json
{
  "Effect": "Allow",
  "Action": [
    "s3:PutObject",
    "s3:GetObject"
  ],
  "Resource": "arn:aws:s3:::agent-sessions-bucket/production/*"
}
```

**Trade-offs:**
- ✅ Multi-server support - all servers access same S3 bucket
- ✅ Durable - S3 provides 99.999999999% durability
- ✅ Scalable - handles millions of sessions
- ⚠️ Latency - S3 access slower than local filesystem (~50-200ms per save/load)
- ❌ AWS dependency - requires AWS credentials and S3 bucket

**When to use:**
- Production deployments with multiple servers
- Horizontal scaling (load-balanced agents)
- Team environments where multiple developers share sessions
- High-reliability requirements

---

## Session IDs

Session IDs determine which conversation to restore. Same ID = same conversation.

**Patterns:**

| Use Case | Session ID Pattern | Example |
|----------|-------------------|---------|
| Single user, single conversation | `"main-session"` | `"main-session"` |
| Multi-user application | `user-{user_id}` | `"user-12345"` |
| Multi-conversation per user | `user-{user_id}-conv-{conv_id}` | `"user-12345-conv-789"` |
| Temporary sessions | `temp-{timestamp}` | `"temp-1679012345"` |
| Ticket-based | `ticket-{ticket_id}` | `"ticket-ABC-123"` |

**Important:**
- Session IDs are case-sensitive
- Use URL-safe characters (letters, numbers, hyphens, underscores)
- Avoid special characters that complicate file paths or S3 keys
- Don't include PII (personally identifiable information) in session IDs

---

## Comparison Table

| Strategy | Storage | Speed | Multi-Server | Durability | Best For |
|----------|---------|-------|--------------|------------|----------|
| **File Session** | Local filesystem | Fast (< 10ms) | No | Medium (single disk) | Development, single-server apps |
| **S3 Session** | Amazon S3 | Slower (50-200ms) | Yes | High (S3 redundancy) | Production, multi-server, high reliability |

---

## How to Choose

**Decision tree:**

1. **Is this production?** → No: use **File Session**, Yes: continue
2. **Do you have multiple servers?** → Yes: use **S3 Session**, No: continue
3. **Do you need high durability?** → Yes: use **S3 Session**, No: use **File Session**
4. **Is latency critical?** → Yes: use **File Session**, No: use **S3 Session**

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Session not loading | Wrong session ID | Check that `session_id` matches between runs |
| S3 access denied | Missing IAM permissions | Add `s3:GetObject` and `s3:PutObject` to IAM role |
| File not found error | Storage directory doesn't exist | `FileSessionManager` creates it automatically; check file permissions |
| Old conversation loaded | Same session ID reused | Use unique session IDs per conversation or delete old session file |
| Session file corrupted | Partial write during crash | Delete corrupted file and restart conversation |

---

## Best Practices

1. **Use meaningful session IDs** - `user-12345` is better than `session-1`
2. **Set session ID early** - before first agent call
3. **Monitor session storage size** - purge old sessions periodically (file or S3)
4. **Test restore logic** - verify sessions load correctly after restart
5. **Handle missing sessions gracefully** - new session ID starts fresh conversation

---

## Advanced: Custom Session Managers

You can implement custom session managers for other storage backends:

```python
from strands.session import SessionManager

class RedisSessionManager(SessionManager):
    def __init__(self, session_id, redis_url):
        super().__init__(session_id)
        self.redis_client = redis.from_url(redis_url)
    
    def save(self, messages):
        # Save messages to Redis
        self.redis_client.set(f"session:{self.session_id}", json.dumps(messages))
    
    def load(self):
        # Load messages from Redis
        data = self.redis_client.get(f"session:{self.session_id}")
        return json.loads(data) if data else []
```

Implement `save()` and `load()` methods for any storage backend: Redis, PostgreSQL, DynamoDB, etc.

---

## Next Steps

Continue to [Module 10: Agent Delegation](../10-agent-delegation/README.md) to learn how to build hierarchical agent systems where parent agents delegate tasks to specialized child agents.

---

## Resources

- [Strands Session Management Documentation](https://strandsagents.com/latest/session-management/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)
- [Amazon S3 Documentation](https://docs.aws.amazon.com/s3/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el)

---

## FAQ

**What happens if the session file is corrupted?**

If a session file becomes corrupted (e.g., partial write during crash), the agent may fail to load it and throw a JSON parse error. Delete the corrupted file (`rm ./sessions/{session_id}.json`) and restart - the agent will start a fresh conversation. For S3, delete the object (`aws s3 rm s3://bucket/prefix/session_id.json`). To prevent corruption, ensure graceful shutdown where possible.

**Can I share sessions between different agents?**

Yes, if they use the same `session_id` and session manager type (file or S3). However, sessions store conversation history - if agents have different tools or system prompts, replaying tool calls may fail. Best practice: use separate session IDs per agent unless they're identical configurations.

**How do I migrate sessions from file storage to S3?**

Read the local JSON file and upload it to S3 at the correct key path. Example: `aws s3 cp ./sessions/user-123.json s3://bucket/production/user-123.json`. Then update your code to use `S3SessionManager` instead of `FileSessionManager`. The session format is identical (JSON), so no transformation needed.

**What's the storage limit for session size?**

File session manager: limited by filesystem. S3 session manager: S3 object size limit is 5TB, but practical limit is ~100MB for performance. If conversations grow beyond that, use `SummarizingConversationManager` to compress old messages before they reach the session manager.

**Can I use environment-specific session IDs (dev vs prod)?**

Yes. Include environment in the session ID or S3 prefix. Example: `session_id=f"dev-user-{user_id}"` for development, `session_id=f"prod-user-{user_id}"` for production. Or use S3 prefix: `prefix="dev/"` vs `prefix="prod/"`. This keeps dev and prod sessions separate even if they share the same S3 bucket.

---

## Contributing

Contributions are welcome! See [CONTRIBUTING](../../CONTRIBUTING.md) for more information.

---

## Security

If you discover a potential security issue in this project, notify AWS/Amazon Security via the [vulnerability reporting page](http://aws.amazon.com/security/vulnerability-reporting/?trk=87c4c426-cddf-4799-a299-273337552ad8&sc_channel=el). Please do **not** create a public GitHub issue.

---

## License

This library is licensed under the MIT-0 License. See the [LICENSE](../../LICENSE) file for details.
