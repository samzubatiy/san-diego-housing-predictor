import os
import json
import boto3

sm_runtime = boto3.client("sagemaker-runtime", region_name="us-east-1")
SAGEMAKER_ENDPOINT = os.environ["SAGEMAKER_ENDPOINT"]

def lambda_handler(event, context):
    try:
        body = json.loads(event["body"])
        required_fields = ["neighborhood", "bedrooms", "bathrooms", "sqft", "year_built"]

        if not all(field in body for field in required_fields):
            return {
                "statusCode": 400,
                "headers": {
                    "Access-Control-Allow-Origin": "*"
                },
                "body": json.dumps({"error": "Missing required fields"})
            }

        csv_payload = f"{body['neighborhood']},{body['bedrooms']},{body['bathrooms']},{body['sqft']},{body['year_built']}"

        response = sm_runtime.invoke_endpoint(
            EndpointName=SAGEMAKER_ENDPOINT,
            ContentType="text/csv",
            Accept="application/json",
            Body=csv_payload.encode("utf-8")
        )

        prediction = json.loads(response["Body"].read())
        predicted_value = prediction["predictions"][0]["score"]

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"prediction": predicted_value})
        }


    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"error": str(e)})
        }
