"""Customer service agent with AgentCore Memory for persistent context across sessions."""

import os
from strands import Agent
from strands.tools.mcp import MCPClient
from bedrock_agentcore.memory.integrations.strands.config import (
    AgentCoreMemoryConfig,
    RetrievalConfig,
)
from bedrock_agentcore.memory.integrations.strands.session_manager import (
    AgentCoreMemorySessionManager,
)

# --- Configuration ---
GATEWAY_ENDPOINT_URL = os.environ.get("AGENTCORE_GATEWAY_URL", "YOUR_GATEWAY_ENDPOINT_URL")
MEMORY_ID = os.environ.get("BEDROCK_AGENTCORE_MEMORY_ID", "YOUR_MEMORY_ID")
REGION = "us-east-1"

# --- Memory Configuration ---
config = AgentCoreMemoryConfig(
    memory_id=MEMORY_ID,
    session_id="session-001",
    actor_id="customer-sarah",
    retrieval_config={
        "/users/{actorId}/facts": RetrievalConfig(),
        "/users/{actorId}/preferences": RetrievalConfig(),
    },
)

session_manager = AgentCoreMemorySessionManager(
    agentcore_memory_config=config,
    region_name=REGION,
)

# --- MCP Client for Gateway Tools ---
gateway_mcp = MCPClient(
    command="uvx",
    args=[
        "mcp-proxy-for-aws@latest",
        GATEWAY_ENDPOINT_URL,
        "--metadata", f"AWS_REGION={REGION}",
    ],
)

# --- Agent ---
agent = Agent(
    tools=[gateway_mcp],
    session_manager=session_manager,
    system_prompt=(
        "You are a customer service agent for an e-commerce company. "
        "You help customers check their account info, order status, and process refunds. "
        "Be helpful, concise, and professional. "
        "Remember customer preferences and past interactions."
    ),
)

if __name__ == "__main__":
    print("Customer Service Agent (with AgentCore Memory)")
    print("=" * 50)
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ("quit", "exit"):
            break
        result = agent(user_input)
        print()
