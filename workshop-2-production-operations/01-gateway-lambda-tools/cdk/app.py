#!/usr/bin/env python3
"""CDK app entry point for the customer service Lambda tools stack."""

import aws_cdk as cdk
from stack import CustomerServiceToolsStack

app = cdk.App()
CustomerServiceToolsStack(app, "CustomerServiceToolsStack")
app.synth()
