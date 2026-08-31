# San Diego Housing Predictor

A full-stack web application that predicts residential home prices in the San Diego
area. A gradient-boosted regression model is trained with Amazon SageMaker Autopilot
and served through a serverless API behind a static front end on a custom domain.

Live site: https://sandiegohousingapp.com

**Status: inference is currently disabled to avoid ongoing cost.** The static site and
the API both remain deployed, but the SageMaker real-time endpoint that backs the
prediction call has been torn down. The front end detects this and displays
"This site is temporarily disabled (for cost purposes)." rather than failing with a
raw error. See [Re-enabling inference](#re-enabling-inference) to bring it back.

## Architecture

```
Browser
   |
   v
Route 53  (sandiegohousingapp.com)
   |
   v
CloudFront  (TLS, edge caching)
   |
   v
S3 static website bucket  ->  frontend/index.html
   |
   |  POST /predict  (fetch)
   v
API Gateway  (REST, "prod" stage, CORS enabled)
   |
   v
Lambda  (Python 3.12)  ->  san_diego_housing_api/lambda_handler.py
   |
   |  InvokeEndpoint (text/csv)
   v
SageMaker real-time endpoint
   |
   +-- sklearn feature-transform container
   +-- XGBoost 1.3-1 regression model
```

The Lambda is deliberately thin: it validates the request body, flattens the five
features into a CSV row, invokes the SageMaker endpoint, and unwraps the score. All
model logic lives in the SageMaker inference pipeline, so the model can be retrained
and redeployed without touching application code.

## Repository layout

| Path | Contents |
| --- | --- |
| `app.py` | CDK application entrypoint |
| `cdk.json` | CDK toolkit configuration |
| `infrastructure/` | CDK stack defining Lambda, API Gateway, and CORS |
| `san_diego_housing_api/` | Lambda function source (the CDK asset directory) |
| `frontend/` | Static single-page front end deployed to S3 |
| `data/` | Training dataset |
| `docs/MODEL.md` | Model card: training procedure and evaluation metrics |

## The model

Trained with SageMaker Autopilot as a regression problem on `price`, using MSE as the
optimization objective. Autopilot ran a Bayesian hyperparameter search across 100
training jobs; the winning candidate was XGBoost 1.3-1 paired with an sklearn
feature-transform step.

Validation metrics for the selected model:

| Metric | Value |
| --- | --- |
| R-squared | 0.9914 |
| RMSE | $117,340 |
| MAE | $88,008 |
| MSE | 1.377e10 |

Mean home price in the dataset is $2,301,370, so mean absolute error is roughly
3.8 percent of average price.

Full details, including the winning hyperparameters and important caveats about the
dataset, are in [docs/MODEL.md](docs/MODEL.md). Read the caveats before quoting these
numbers: the dataset is synthetic, which materially affects how the R-squared should
be interpreted.

## API

Single endpoint, `POST /predict`.

Request:

```json
{
  "neighborhood": "La Jolla",
  "bedrooms": 4,
  "bathrooms": 3,
  "sqft": 2500,
  "year_built": 2000
}
```

Response:

```json
{ "prediction": 2847193.5 }
```

All five fields are required. `neighborhood` must be one of the twelve values listed
in [data/README.md](data/README.md). Missing fields return HTTP 400; upstream failures
return HTTP 500 with an `error` key.

## Deploying

Prerequisites: an AWS account with credentials configured, Python 3.12, Node.js, and
the AWS CDK toolkit (`npm install -g aws-cdk`).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cdk bootstrap
cdk deploy
```

The stack outputs `APIURL`, the full URL of the `/predict` resource.

The front end is a single self-contained HTML file with no build step. Deploy it by
syncing to the site bucket and invalidating the CDN:

```bash
aws s3 cp frontend/index.html s3://<your-bucket>/index.html --content-type text/html
aws cloudfront create-invalidation --distribution-id <your-distribution-id> --paths "/index.html" "/"
```

The API URL is hard-coded in `frontend/index.html`; update it to match your own
`APIURL` output before deploying the front end.

## Re-enabling inference

The trained model artifacts are still in S3 and the SageMaker model objects still
exist, so restoring predictions does not require retraining. Recreate an endpoint
configuration and endpoint from the existing Autopilot model, then point the Lambda at
it by setting the `SAGEMAKER_ENDPOINT` environment variable (default:
`san-diego-housing-predictor`).

Because traffic is low and bursty, a serverless inference endpoint config is a better
fit than the real-time endpoint originally used. It scales to zero, so there is no
idle cost between requests, which is what made the original deployment worth tearing
down in the first place.

## Notes on this repository

This repository was reconstructed from the deployed AWS resources. `infrastructure/`,
`san_diego_housing_api/`, `frontend/`, and `data/` are the original deployed artifacts.
`app.py`, `cdk.json`, `requirements.txt`, and `.gitignore` are standard CDK project
scaffolding recreated to make the stack deployable from a clean checkout.

One structural change was made: the CDK stack file originally sat inside the Lambda
asset directory, which caused the infrastructure code to be bundled into the deployed
function package. It now lives in `infrastructure/`, so only handler code ships to
Lambda. The `Code.from_asset("san_diego_housing_api")` path in the stack is unchanged
and still resolves correctly.
