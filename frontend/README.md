# Front end

A single self-contained HTML file. No framework, no build step, no dependencies.
Styles and the prediction script are inlined, so deploying is a matter of copying one
file into the site bucket.

## Structure

A form collects the five model inputs: neighborhood as a select, and bedrooms,
bathrooms, square footage, and year built as numeric inputs. Submitting POSTs a JSON
body to the API Gateway `/predict` endpoint and renders the returned price.

## Validation and error handling

Client-side checks run before any network call: numeric fields must parse, and
bedrooms and bathrooms are each capped at 25 to reject obvious nonsense before it
reaches the model.

Response handling covers three failure paths, all of which resolve to the same
message when the backend model is not running:

- A non-OK HTTP status from API Gateway.
- A 200 response carrying an `error` key, matched against SageMaker `InvokeEndpoint`
  and "endpoint not found" patterns.
- A thrown exception, covering network failure, CORS rejection, and timeout.

In each case the page displays "This site is temporarily disabled (for cost
purposes)." Any other backend error is surfaced verbatim so real failures stay
debuggable rather than being masked by the disabled message.

## Configuration

The API Gateway URL is hard-coded in the fetch call. Update it to match the `APIURL`
output of the CDK stack when deploying to a different account.

## Deploying

```bash
aws s3 cp index.html s3://<your-bucket>/index.html --content-type text/html
aws cloudfront create-invalidation --distribution-id <your-distribution-id> --paths "/index.html" "/"
```

The CloudFront invalidation is required. Without it the edge cache will keep serving
the previous version of the page.
