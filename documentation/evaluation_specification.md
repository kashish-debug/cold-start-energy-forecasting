# Member 2 Evaluation Specification

Status: nMAE definition finalized by both members.
Overall Protocol Version 1.1 approval: Pending.

## MAE
Building-level mean absolute error over valid forecast timestamps.

## RMSE
Building-level root mean squared error over valid forecast timestamps.

## nMAE
Building-level MAE divided by mean actual electricity consumption over the same valid forecast timestamps.

## Macro-nMAE
Unweighted arithmetic mean of valid building-level nMAE values.

## Exclusion rules
- Zero or negative mean actual consumption: nMAE = NaN.
- Excluded buildings remain eligible for MAE and RMSE.
- Report nMAE exclusion counts by season, model and history length.

## Seasons
- Summer 2016: 2016-07-18 00:00:00
- Autumn 2016: 2016-10-17 00:00:00
- Winter 2017: 2017-01-16 00:00:00
- Spring 2017: 2017-04-17 00:00:00

## Integration files
- evaluation/predictions.csv
- evaluation/metrics.csv

## Implementation restriction
No evaluation or model implementation until both members approve Protocol Version 1.1 in writing.
