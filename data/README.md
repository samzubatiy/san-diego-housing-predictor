# Dataset

`san_diego_housing_data.csv` is the training dataset supplied to SageMaker Autopilot.

- 6,000 rows plus a header
- 12 neighborhoods, exactly 500 rows each
- 5 input features and 1 target

## Schema

| Column | Type | Range | Role |
| --- | --- | --- | --- |
| `neighborhood` | categorical | 12 values, see below | feature |
| `bedrooms` | integer | 1 to 6 | feature |
| `bathrooms` | integer | 1 to 5 | feature |
| `sqft` | integer | 801 to 5,000 | feature |
| `year_built` | integer | 1950 to 2023 | feature |
| `price` | integer | 351,658 to 6,107,391 | target |

Aggregate price statistics: mean $2,301,370, median $1,973,990, standard deviation
$1,267,085.

## Neighborhoods

Implied price per square foot is the `sqft` coefficient from a linear fit within
each neighborhood. It is included to show the spread the model has to capture.

| Neighborhood | Rows | Mean price | Implied $/sqft |
| --- | --- | --- | --- |
| Del Mar | 500 | $3,256,049 | $1,139 |
| La Jolla | 500 | $3,300,029 | $1,103 |
| Rancho Santa Fe | 500 | $3,078,218 | $1,047 |
| Ocean Beach | 500 | $2,768,695 | $925 |
| Hillcrest | 500 | $2,759,402 | $902 |
| Coronado | 500 | $2,671,503 | $891 |
| Point Loma | 500 | $2,682,206 | $885 |
| Scripps Ranch | 500 | $2,055,067 | $677 |
| El Cajon | 500 | $1,353,640 | $444 |
| Oceanside | 500 | $1,273,812 | $405 |
| San Ysidro | 500 | $1,236,707 | $398 |
| Chula Vista | 500 | $1,181,111 | $385 |

Neighborhood is by far the strongest predictor: the gap between the cheapest and most
expensive neighborhood is roughly a factor of three in both mean price and price per
square foot.

## Provenance

This data is synthetic. It was generated programmatically rather than collected from
listings or public transaction records. The perfectly balanced 500-rows-per-neighborhood
distribution, the round bounds on `sqft` and `year_built`, and the independence of
bedroom and bathroom counts all point to a generating script rather than observed data.

This does not make the dataset useless. It is a reasonable stand-in for exercising a
training and deployment pipeline end to end, which is what this project is about. But
it does mean model metrics measure recovery of a generating function rather than
real-world pricing accuracy. See [../docs/MODEL.md](../docs/MODEL.md) for what that
implies about the reported R-squared.
