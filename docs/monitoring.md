# Monitoring

## Application signals

The `/metrics` endpoint exposes request totals, latency histograms, and prediction counts. At minimum, alert on sustained server errors, health-check failures, and latency increases.

## Model signals

Track prediction volume, label distribution, confidence distribution, reviewed correctness, and input-length changes. A shift in predictions is a signal to investigate—not proof of drift by itself.

Recommended review loop:

1. Sample predictions and collect human labels.
2. Compare production labels with the training distribution.
3. Calculate per-class precision, recall, and F1 on reviewed tickets.
4. Retrain only after validating data quality and leakage.
5. Promote a new model only when it passes an agreed quality threshold.

## Retrieval and assistant signals

Record retrieved source names, relevance feedback, questions with no result, tool failures, and response latency. Never include passwords, tokens, full payment details, or unnecessary personal data in logs.
