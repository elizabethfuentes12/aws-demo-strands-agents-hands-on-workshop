"""Customer service agent with AgentCore Memory for persistent context across sessions."""

import os

import boto3
from bedrock_agentcore.memory.integrations.strands.memorystore import create_agentcore_memory_stores
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.memory import MemoryManager
from strands.tools.mcp import MCPClient

# --- Configuration (GatewayUrl and MemoryId outputs of the Module 1 CDK stack) ---
GATEWAY_ENDPOINT_URL = os.environ.get("AGENTCORE_GATEWAY_URL", "YOUR_GATEWAY_ENDPOINT_URL")
MEMORY_ID = os.environ.get("BEDROCK_AGENTCORE_MEMORY_ID", "YOUR_MEMORY_ID")
REGION = os.environ.get("AWS_REGION") or boto3.Session().region_name

# --- Memory: recall from both strategy namespaces, write turns for server-side extraction ---
stores = create_agentcore_memory_stores(
    memory_id=MEMORY_ID,
    actor_id="customer-sarah",
    session_id="session-001",
    namespaces=[
        {"namespace": "/users/{actorId}/facts", "writable": True},
        {"namespace": "/users/{actorId}/preferences"},
    ],
    extraction=True,
    region_name=REGION,
)
memory_manager = MemoryManager(stores=stores)

# --- MCP Client for Gateway Tools ---
gateway_mcp = MCPClient(
    lambda: aws_iam_streamablehttp_client(
        endpoint=GATEWAY_ENDPOINT_URL,
        aws_region=REGION,
        aws_service="bedrock-agentcore",
    )
)

# --- Agent ---
agent = Agent(
    tools=[gateway_mcp],
    memory_manager=memory_manager,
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
