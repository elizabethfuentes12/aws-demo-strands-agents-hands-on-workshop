# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0
"""AWS Solutions Architect Agent — AgentCore Runtime entry point.

Connects to remote MCP servers to provide AWS knowledge and pricing guidance.
This agent wraps the interactive CLI agent from Module 3 for production deployment.
"""

import os
from bedrock_agentcore import BedrockAgentCoreApp
from mcp import stdio_client, StdioServerParameters
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# --- Configuration ---
_region = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))

SYSTEM_PROMPT = """You are an AWS Solutions Architect. You help users design and build
well-architected solutions on AWS. Use the available tools to provide accurate, up-to-date
guidance on AWS services, architecture patterns, and pricing. When users ask about costs,
use the pricing tools to give real numbers. Always cite relevant documentation when possible."""

# --- AgentCore App Setup ---
app = BedrockAgentCoreApp()


@app.entrypoint
def invoke(payload, context=None):
    """Entry point for AgentCore Runtime invocations."""

    # Configure model
    model = BedrockModel(region_name=_region)

    # Remote MCP server (Streamable HTTP) — AWS docs, best practices, architecture guidance
    aws_knowledge = MCPClient(
        lambda: streamablehttp_client("https://knowledge-mcp.global.api.aws"),
        prefix="knowledge"
    )

    # Local MCP server (stdio via uvx) — real-time AWS pricing data
    aws_pricing = MCPClient(
        lambda: stdio_client(StdioServerParameters(
            command="uvx",
            args=["awslabs.aws-pricing-mcp-server@latest"],
            env={
                "FASTMCP_LOG_LEVEL": "ERROR",
                "AWS_PROFILE": os.environ.get("AWS_PROFILE", "default"),
                "AWS_REGION": _region,
            }
        )),
        prefix="pricing"
    )

    # Create agent with MCP tools
    agent = Agent(
        model=model,
        tools=[aws_knowledge, aws_pricing],
        system_prompt=SYSTEM_PROMPT
    )

    # Extract prompt from payload
    prompt = payload if isinstance(payload, str) else payload.get("prompt", "")

    # Invoke agent
    result = agent(prompt)

    # Extract tool usage metrics
    tools_used = []
    if hasattr(result, 'metrics') and hasattr(result.metrics, 'tool_metrics'):
        tool_metrics = result.metrics.tool_metrics
        tools_used = list(tool_metrics.keys())

        app.logger.info(f"Tool metrics found: {len(tools_used)} tools")
        for tool_name, metrics in tool_metrics.items():
            app.logger.info(f"  Tool: {tool_name}, Calls: {metrics.call_count if hasattr(metrics, 'call_count') else 'unknown'}")

    # Return response with metadata
    return {
        "response": str(result),
        "tools_used": tools_used
    }


if __name__ == "__main__":
    app.run()
