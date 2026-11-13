# Member 1 and Member 2 Integration Contract

Status: Proposed - pending final methodology audit.

## Prediction file
Path: evaluation/predictions.csv

Columns:
season, forecast_start, building_id, site_id, history_days, model, timestamp, actual, predicted

## Metrics file
Path: evaluation/metrics.csv

Columns:
season, model, history_days, mae, rmse, nmae, n_buildings, n_forecast_points

## Models
- Model A: Global Average Daily Profile
- Model B: Similarity-Based kNN

## History lengths
1, 3, 7, 14 days

## Forecast horizon
7 days (168 hours)

## Integration rules
- Do not invent prediction records.
- Do not change agreed column names independently.
- Use actual generated model outputs.
- Confirm nMAE formula and season labels with Member 1.
- Keep model implementation separate from Member 2 evaluation code.
