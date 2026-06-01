"""CDK stack that deploys customer service tools as Lambda functions for AgentCore Gateway."""

import os
from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_iam as iam,
    CfnOutput,
)
from constructs import Construct


class CustomerServiceToolsStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Path to Lambda function code (relative to cdk/ directory)
        lambda_base = os.path.join(os.path.dirname(__file__), "..", "lambda_tools")

        # --- Lambda Functions ---

        self.lookup_customer_fn = _lambda.Function(
            self,
            "LookupCustomerFn",
            function_name="customer-service-lookup-customer",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=_lambda.Code.from_asset(os.path.join(lambda_base, "lookup_customer")),
            timeout=Duration.seconds(10),
            memory_size=128,
            description="Looks up a customer by ID",
        )

        self.get_order_history_fn = _lambda.Function(
            self,
            "GetOrderHistoryFn",
            function_name="customer-service-get-order-history",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=_lambda.Code.from_asset(os.path.join(lambda_base, "get_order_history")),
            timeout=Duration.seconds(10),
            memory_size=128,
            description="Gets order history for a customer",
        )

        self.process_refund_fn = _lambda.Function(
            self,
            "ProcessRefundFn",
            function_name="customer-service-process-refund",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=_lambda.Code.from_asset(os.path.join(lambda_base, "process_refund")),
            timeout=Duration.seconds(10),
            memory_size=128,
            description="Processes a refund for an order",
        )

        # --- Outputs ---

        CfnOutput(self, "LookupCustomerArn", value=self.lookup_customer_fn.function_arn)
        CfnOutput(self, "GetOrderHistoryArn", value=self.get_order_history_fn.function_arn)
        CfnOutput(self, "ProcessRefundArn", value=self.process_refund_fn.function_arn)
