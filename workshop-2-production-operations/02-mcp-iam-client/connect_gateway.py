"""Connect to AgentCore Gateway via MCP IAM client and run the customer service agent."""

import os
from strands import Agent
from strands.tools.mcp import MCPClient

# Replace with your Gateway endpoint URL from Module 1
GATEWAY_ENDPOINT_URL = os.environ.get("AGENTCORE_GATEWAY_URL", "YOUR_GATEWAY_ENDPOINT_URL")
REGION = "us-east-1"

# Connect to Gateway using MCP proxy with IAM auth
gateway_mcp = MCPClient(
    command="uvx",
    args=[
        "mcp-proxy-for-aws@latest",
        GATEWAY_ENDPOINT_URL,
        "--metadata", f"AWS_REGION={REGION}",
    ],
)

# Create the agent with Gateway tools
agent = Agent(
    tools=[gateway_mcp],
    system_prompt=(
        "You are a customer service agent for an e-commerce company. "
        "You help customers check their account info, order status, and process refunds. "
        "Be helpful, concise, and professional."
    ),
)

if __name__ == "__main__":
    print("Customer Service Agent (connected via AgentCore Gateway)")
    print("=" * 55)
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ("quit", "exit"):
            break
        result = agent(user_input)
        print()
