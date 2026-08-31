#!/usr/bin/env python3
"""CDK application entrypoint for the San Diego Housing Predictor API."""

import os

import aws_cdk as cdk

from infrastructure.san_diego_housing_api_stack import SanDiegoHousingApiStack

app = cdk.App()

SanDiegoHousingApiStack(
    app,
    "SanDiegoHousingApiStack",
    env=cdk.Environment(
        account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
        region=os.environ.get("CDK_DEFAULT_REGION", "us-east-1"),
    ),
)

app.synth()
