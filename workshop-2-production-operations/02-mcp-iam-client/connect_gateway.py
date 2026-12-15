"""Connect to AgentCore Gateway via MCP IAM client and run the customer service agent."""

import os

import boto3
from mcp_proxy_for_aws.client import aws_iam_streamablehttp_client
from strands import Agent
from strands.tools.mcp import MCPClient

# GatewayUrl output of the Module 1 CDK stack
GATEWAY_ENDPOINT_URL = os.environ.get("AGENTCORE_GATEWAY_URL", "YOUR_GATEWAY_ENDPOINT_URL")
REGION = os.environ.get("AWS_REGION") or boto3.Session().region_name

# Connect to Gateway over streamable HTTP, signing every request with SigV4 (your AWS credentials)
gateway_mcp = MCPClient(
    lambda: aws_iam_streamablehttp_client(
        endpoint=GATEWAY_ENDPOINT_URL,
        aws_region=REGION,
        aws_service="bedrock-agentcore",
    )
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
