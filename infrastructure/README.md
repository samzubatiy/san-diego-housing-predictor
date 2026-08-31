# Infrastructure

AWS CDK stack, in Python, defining the serverless API tier.

## Resources

| Construct | Resource |
| --- | --- |
| `SanDiegoHousingLambda` | Lambda function, Python 3.12, 512 MB, 30 s timeout |
| `SanDiegoHousingApi` | API Gateway REST API, stage `prod` |
| `predict` | `POST /predict` resource, Lambda proxy integration |

CORS preflight is configured on the API with all origins allowed and `OPTIONS` and
`POST` methods permitted, which is what lets the static S3 front end call the API
from a different origin.

The stack exports one output, `APIURL`, containing the full URL of the `/predict`
resource.

## What is not in this stack

The S3 site bucket, CloudFront distribution, Route 53 hosted zone, and the SageMaker
model and endpoint were provisioned outside this stack. Only the API tier is defined
here. Bringing the hosting and model-serving layers under CDK as well would be the
natural next step, and would make the whole system reproducible from a clean account
with a single `cdk deploy`.

## Deploying

From the repository root:

```bash
cdk deploy
```

The Lambda asset path in the stack, `Code.from_asset("san_diego_housing_api")`, is
resolved relative to the directory `cdk.json` lives in, so deploys must be run from
the repository root.
