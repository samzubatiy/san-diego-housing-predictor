from aws_cdk import (
    Stack,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    Duration,
    CfnOutput,
)
from constructs import Construct
import os

class SanDiegoHousingApiStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Lambda function to call SageMaker endpoint
        lambda_fn = _lambda.Function(
            self, "SanDiegoHousingLambda",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="lambda_handler.lambda_handler",
            code=_lambda.Code.from_asset("san_diego_housing_api"),
            environment={
                "SAGEMAKER_ENDPOINT": os.environ.get("SAGEMAKER_ENDPOINT", "san-diego-housing-predictor")
            },
            timeout=Duration.seconds(30),
            memory_size=512,
        )

        # API Gateway Rest API (non-proxy mode)
        api = apigw.RestApi(
            self, "SanDiegoHousingApi",
            deploy_options=apigw.StageOptions(stage_name="prod"),
            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=["OPTIONS", "POST"],
                allow_headers=["Content-Type"]
            )
        )

        # Create Lambda integration
        integration = apigw.LambdaIntegration(lambda_fn)

        # Add 'predict' resource under root
        predict_resource = api.root.add_resource("predict")

        # Add POST method with Lambda integration and CORS headers
        predict_resource.add_method(
            "POST",
            integration,
            method_responses=[{
                'statusCode': '200',
                'responseParameters': {
                    'method.response.header.Access-Control-Allow-Origin': True,
                }
            }]
        )

        # CfnOutput for API URL
        CfnOutput(self, "APIURL", value=api.url + "predict")


