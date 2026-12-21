# Architecture

## Runtime flow

1. The browser sends ticket text to `POST /api/tickets`.
2. Pydantic validates length and shape before application logic runs.
3. Three independent TF-IDF pipelines predict category, priority, and sentiment.
4. Each pipeline returns its selected label and the full probability distribution.
5. The retriever compares the ticket vector with internal Markdown documents using cosine similarity.
6. The response component combines predictions and the retrieved title into a grounded draft.
7. SQLAlchemy writes the ticket plus three prediction records in one transaction.
8. The API returns the complete record and increments Prometheus counters.

## Assistant flow

The assistant is deliberately transparent and bounded. It chooses among four tools:

- `get_ticket` retrieves a specific ticket.
- `get_prediction` explains the stored priority confidence.
- `ticket_statistics` performs aggregate database counts.
- `search_docs` retrieves relevant internal documentation.

It cannot modify tickets, call arbitrary URLs, execute shell commands, or invent database records.

## Model lifecycle

`helpdesk-train` validates the CSV, creates deterministic stratified splits, evaluates each model, then refits each pipeline on all available rows. It saves a joblib bundle and a JSON metrics artifact. Generated artifacts are ignored because they can be reproduced from source data and code.

Production systems should store artifacts in object storage, version the dataset, and require a quality gate before promotion.
