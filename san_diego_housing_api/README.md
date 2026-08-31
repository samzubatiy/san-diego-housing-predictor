# Lambda function

The prediction handler. Deployed by CDK as the asset for the
`SanDiegoHousingLambda` function; see [../infrastructure/](../infrastructure/).

- Runtime: Python 3.12
- Handler: `lambda_handler.lambda_handler`
- Memory: 512 MB
- Timeout: 30 seconds

## Behavior

1. Parses the JSON request body.
2. Verifies all five required fields are present: `neighborhood`, `bedrooms`,
   `bathrooms`, `sqft`, `year_built`. Returns HTTP 400 if any are missing.
3. Flattens the features into a single CSV row, in the column order the model's
   feature-transform container expects.
4. Calls `InvokeEndpoint` on the SageMaker endpoint with content type `text/csv`.
5. Unwraps `predictions[0].score` from the response and returns it as `prediction`.

Any exception is caught and returned as HTTP 500 with an `error` key. This is what the
front end keys on to display its disabled message when the SageMaker endpoint is not
running.

Every response sets `Access-Control-Allow-Origin: *`, including error paths, so that
the browser can read error bodies rather than reporting an opaque CORS failure.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `SAGEMAKER_ENDPOINT` | `san-diego-housing-predictor` | Name of the endpoint to invoke |

The field order in the CSV payload is positional and must match the order the model
was trained on. Changing the feature order here without retraining will produce
silently wrong predictions rather than an error.

## Note on ordering

`boto3.client` is instantiated at module scope so the client is reused across warm
invocations rather than rebuilt per request.
