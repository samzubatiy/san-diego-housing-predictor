# Model card: San Diego housing price regressor

## Overview

| Field | Value |
| --- | --- |
| Task | Tabular regression |
| Target | `price` (USD) |
| Framework | XGBoost 1.3-1, via SageMaker Autopilot |
| Training method | SageMaker Autopilot, Bayesian hyperparameter search |
| Autopilot job | `san-diego-housing-data-training` |
| Tuning job | `san-diego-housing-data-traininUM` |
| Winning candidate | `san-diego-housing-data-traininUM-090-d0c9bad6` |
| Trained | July 22, 2025 |

## Data

6,000 records, split by Autopilot into 4,806 training rows and 1,194 validation rows.
Five input features: `neighborhood`, `bedrooms`, `bathrooms`, `sqft`, `year_built`.
See [../data/README.md](../data/README.md) for the full schema and distributions.

## Training procedure

Autopilot was given the raw CSV and the target column, and resolved the problem type
to regression with MSE as the optimization objective. It generated candidate pipelines,
then ran a Bayesian hyperparameter search of 100 training jobs (10 in parallel, against
a candidate ceiling of 250). All 100 trials completed and produced a valid objective
value.

The winning candidate is a two-container inference pipeline:

1. `sagemaker-sklearn-automl:2.5-1-cpu-py3` for feature transformation, which handles
   the categorical `neighborhood` column and emits sparse recordIO-protobuf.
2. `sagemaker-xgboost:1.3-1-cpu-py3` for the regression model itself.

Winning hyperparameters:

| Hyperparameter | Value |
| --- | --- |
| `num_round` | 1024 |
| `max_depth` | 8 |
| `eta` | 0.00828 |
| `gamma` | 32.535 |
| `alpha` | 1.484 |
| `lambda` | 2.566e-06 |
| `min_child_weight` | 32.0 |
| `subsample` | 1.0 |
| `colsample_bytree` | 1.0 |

The low learning rate combined with a high round count and strong `gamma` and
`min_child_weight` regularization is a conservative configuration: many small,
heavily-pruned trees rather than a few aggressive ones.

## Evaluation

Metrics reported by Autopilot on the 1,194-row validation split:

| Metric | Value | As share of mean price |
| --- | --- | --- |
| R-squared | 0.9914 | - |
| RMSE | $117,340 | 5.1 percent |
| MAE | $88,008 | 3.8 percent |
| MSE | 1.377e10 | - |

Mean price across the dataset is $2,301,370 and the standard deviation is $1,267,085.

## Caveats

**The dataset is synthetic.** This is the most important thing to know about the
metrics above. The data has hallmarks of programmatic generation: exactly 500 rows per
neighborhood, `sqft` bounded to a clean 801 to 5,000, `year_built` bounded to 1950
through 2023, and bedroom and bathroom counts drawn independently of one another
(the data contains six-bedroom, one-bathroom homes). Prices appear to be generated
from a per-neighborhood price-per-square-foot rate plus noise.

The practical consequence is that an R-squared of 0.9914 measures how well the model
recovered a generating function, not how well it would price real listings. Two
reference points:

- A plain additive linear regression on the same features reaches R-squared 0.9234.
- Fitting a linear model within each neighborhood separately reaches R-squared of
  roughly 0.987 in every one of the twelve neighborhoods.

So most of the signal is recoverable by simple methods, and the gradient-boosted model
captures the remaining neighborhood-by-size interaction that an additive model misses.
That is a genuine and measurable improvement, but it is a much more modest claim than
the headline R-squared implies on its own.

**No holdout test set.** All reported numbers come from the validation split that
Autopilot also used for model selection, so they are mildly optimistic. There is no
untouched test set.

**Not suitable for real valuations.** Because the model was trained on generated data,
it should not be used to price actual property. Retraining on real transaction records
would be required first, and would very likely produce substantially higher error.
