# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: MIT-0
"""AWS Solutions Architect Agent with Long-term Memory — AgentCore Runtime entry point.

Connects to remote MCP servers to provide AWS knowledge and pricing guidance.
This version adds AgentCore Memory integration to remember user preferences across sessions.

Compared to the Module 14 agent, this version:
- Imports AgentCore memory integration classes
- Extracts actor ID from custom HTTP header
- Configures AgentCoreMemorySessionManager
- Enables cross-session memory recall
"""

import os
from bedrock_agentcore import BedrockAgentCoreApp, RequestContext
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig, RetrievalConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager
from mcp import stdio_client, StdioServerParameters
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.models import BedrockModel
from strands.tools.mcp import MCPClient

# --- Configuration ---
_region = os.environ.get("AWS_REGION", os.environ.get("AWS_DEFAULT_REGION", "us-east-1"))
MEMORY_ID = os.environ.get("BEDROCK_AGENTCORE_MEMORY_ID")  # Required for STM_AND_LTM

# HTTP header name for actor ID (normalized to lowercase by AgentCore)
CUSTOM_HEADER_NAME = 'x-amzn-bedrock-agentcore-runtime-custom-actor-id'

SYSTEM_PROMPT = """You are an AWS Solutions Architect with long-term memory. You help users design
and build well-architected solutions on AWS. Use the available tools to provide accurate, up-to-date
guidance on AWS services, architecture patterns, and pricing.

Remember user preferences across sessions:
- Preferred AWS regions
- Programming languages and frameworks they work with
- Architecture patterns they've discussed before
- Budget constraints mentioned previously
- Services they've used or are familiar with

When users ask about costs, use the pricing tools to give real numbers. Always cite relevant
documentation when possible. Personalize recommendations based on remembered preferences."""

# --- AgentCore App Setup ---
app = BedrockAgentCoreApp()

# Global agent instance (reused across invocations in the same container)
_agent = None


def get_or_create_agent(actor_id: str, session_id: str):
    """
    Get existing agent or create new one with memory configuration.
    The agent is cached globally to reuse MCP connection and memory session.
    """
    global _agent

    if _agent is None:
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

        # Configure memory with user facts and preferences
        memory_config = AgentCoreMemoryConfig(
            memory_id=MEMORY_ID,
            session_id=session_id,
            actor_id=actor_id,
            retrieval_config={
                f"/users/{actor_id}/facts": RetrievalConfig(top_k=5, relevance_score=0.5),
                f"/users/{actor_id}/preferences": RetrievalConfig(top_k=5, relevance_score=0.5)
            }
        )
        session_manager = AgentCoreMemorySessionManager(memory_config, _region)
        app.logger.info(f"Memory enabled for actor={actor_id}, session={session_id}")

        # Create agent with MCP tools and memory
        _agent = Agent(
            model=model,
            tools=[aws_knowledge, aws_pricing],
            system_prompt=SYSTEM_PROMPT,
            session_manager=session_manager
        )

    return _agent


@app.entrypoint
def invoke(payload, context: RequestContext = None):
    """Entry point for AgentCore Runtime invocations."""
    app.logger.info("Payload: %s", payload)
    app.logger.info("Context: %s", context)

    if not MEMORY_ID:
        return {"error": "Memory not configured. Set BEDROCK_AGENTCORE_MEMORY_ID environment variable."}

    # Extract actor ID from custom header (normalized to lowercase)
    actor_id = 'default-user'
    if context and hasattr(context, 'request_headers') and context.request_headers:
        actor_id = context.request_headers.get(CUSTOM_HEADER_NAME, 'default-user')
        app.logger.info(f"Actor ID from header '{CUSTOM_HEADER_NAME}': {actor_id}")
    else:
        app.logger.warning("No request headers found in context")

    session_id = context.session_id if context and hasattr(context, 'session_id') else None
    app.logger.info(f"Using actor_id='{actor_id}', session_id='{session_id}'")

    # Get or create agent (lazy loading)
    agent = get_or_create_agent(actor_id, session_id)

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
        "response": result.message.get('content', [{}])[0].get('text', str(result)),
        "tools_used": tools_used
    }


if __name__ == "__main__":
    app.run()
