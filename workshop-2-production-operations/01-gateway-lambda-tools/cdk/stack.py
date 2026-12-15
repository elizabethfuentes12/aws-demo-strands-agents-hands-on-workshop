"""CDK stack: customer service Lambda tools behind an AgentCore Gateway (IAM auth), plus AgentCore Memory."""

import json
import os
from aws_cdk import (
    Stack,
    Duration,
    RemovalPolicy,
    CfnOutput,
    aws_bedrockagentcore as agentcore,
    aws_lambda as _lambda,
    aws_logs as logs,
)
from constructs import Construct

MODULE_DIR = os.path.join(os.path.dirname(__file__), "..")

# tool name -> construct id prefix (output names stay LookupCustomerArn, ...)
TOOLS = {
    "lookup_customer": "LookupCustomer",
    "get_order_history": "GetOrderHistory",
    "process_refund": "ProcessRefund",
}


def load_tool_definition(tool_name: str) -> agentcore.ToolDefinition:
    """Build a Gateway tool definition from tool_schemas/<tool_name>.json."""
    with open(os.path.join(MODULE_DIR, "tool_schemas", f"{tool_name}.json")) as f:
        spec = json.load(f)
    schema = spec["inputSchema"]
    return agentcore.ToolDefinition(
        name=spec["name"],
        description=spec["description"],
        input_schema=agentcore.SchemaDefinition(
            type=agentcore.SchemaDefinitionType.OBJECT,
            required=schema.get("required"),
            properties={
                key: agentcore.SchemaDefinition(
                    type=agentcore.SchemaDefinitionType.of(prop["type"]),
                    description=prop.get("description"),
                )
                for key, prop in schema["properties"].items()
            },
        ),
    )


class CustomerServiceToolsStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- AgentCore Gateway (MCP endpoint, callers sign requests with SigV4) ---

        gateway = agentcore.Gateway(
            self,
            "CustomerServiceGateway",
            description="Customer service tools gateway",
            authorizer_configuration=agentcore.GatewayAuthorizer.using_aws_iam(),
        )

        # --- One ARM64 Lambda per tool, registered as a Gateway target ---

        for tool_name, prefix in TOOLS.items():
            log_group = logs.LogGroup(
                self,
                f"{prefix}Logs",
                retention=logs.RetentionDays.ONE_WEEK,
                removal_policy=RemovalPolicy.DESTROY,
            )
            fn = _lambda.Function(
                self,
                f"{prefix}Fn",
                runtime=_lambda.Runtime.PYTHON_3_13,
                architecture=_lambda.Architecture.ARM_64,
                handler="handler.handler",
                code=_lambda.Code.from_asset(os.path.join(MODULE_DIR, "lambda_tools", tool_name)),
                timeout=Duration.seconds(10),
                memory_size=128,
                log_group=log_group,
                description=f"Customer service tool: {tool_name}",
            )
            gateway.add_lambda_target(
                f"{prefix}Target",
                gateway_target_name=tool_name.replace("_", "-"),
                lambda_function=fn,
                tool_schema=agentcore.ToolSchema.from_inline([load_tool_definition(tool_name)]),
            )
            CfnOutput(self, f"{prefix}Arn", value=fn.function_arn)

        # --- AgentCore Memory: semantic facts + user preferences (used in Module 3) ---

        memory = agentcore.Memory(
            self,
            "CustomerServiceMemory",
            description="Memory for customer service agent",
            expiration_duration=Duration.days(7),
            memory_strategies=[
                agentcore.MemoryStrategy.using_semantic(
                    strategy_name="semantic_facts",
                    namespaces=["/users/{actorId}/facts"],
                ),
                agentcore.MemoryStrategy.using_user_preference(
                    strategy_name="user_preferences",
                    namespaces=["/users/{actorId}/preferences"],
                ),
            ],
        )

        # --- Outputs ---

        CfnOutput(self, "GatewayId", value=gateway.gateway_id)
        CfnOutput(self, "GatewayArn", value=gateway.gateway_arn)
        CfnOutput(self, "GatewayUrl", value=gateway.gateway_url)
        CfnOutput(self, "MemoryId", value=memory.memory_id)
