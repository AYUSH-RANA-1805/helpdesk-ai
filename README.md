# HelpDesk AI

HelpDesk AI is an end-to-end educational support-ticket application. It predicts a ticket's category, priority, and sentiment; retrieves relevant internal documentation; drafts a grounded response; persists the complete decision record; and gives support employees a transparent tool-using assistant.

The repository shows the progression from basic Python and rule-based decisions to measured machine learning and a deployable application. It is a learning project—not a claim that a 60-row demonstration dataset is suitable for making unsupervised production decisions.

## Features

- TF-IDF and logistic-regression models for category, priority, and sentiment
- Held-out evaluation metrics, confusion matrices, and model probabilities
- Algorithm comparison using stratified cross-validation
- Pandas EDA and Matplotlib class-distribution charts
- FastAPI REST API with automatic OpenAPI documentation
- SQLite for zero-configuration development and PostgreSQL for containers
- Browser dashboard with ticket submission, queue, and employee assistant
- Local TF-IDF RAG over Markdown support documentation
- Controlled agent tools for ticket lookup, prediction explanation, statistics, and document search
- Deterministic response drafts that work without an external API key
- Optional PyTorch, Hugging Face Transformer, and MLflow experiments
- Prometheus metrics, structured health endpoint, automated tests, and CI
- Non-root Docker image and Docker Compose deployment

## Architecture

```mermaid
flowchart TD
    U[Customer or support employee] --> UI[Browser UI]
    UI --> API[FastAPI]
    API --> ML[TF-IDF ML models]
    API --> DB[(SQLite or PostgreSQL)]
    API --> RAG[Knowledge retriever]
    API --> AGENT[Tool-using assistant]
    RAG --> DOCS[Markdown knowledge base]
    AGENT --> DB
    AGENT --> RAG
    API --> METRICS[Prometheus metrics]
```

See [Architecture](docs/architecture.md) for request flows and component boundaries.

## Quick start

Requirements: Python 3.13 and Git.

```powershell
git clone https://github.com/AYUSH-RANA-1805/helpdesk-ai.git
Set-Location helpdesk-ai
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m helpdesk_ai.ml.train
helpdesk-serve
```

Open <http://127.0.0.1:8000>. API documentation is available at <http://127.0.0.1:8000/docs>.

The first application start also trains models automatically if the artifact directory is empty.

## Main commands

```powershell
# Explore the dataset and generate charts
helpdesk-analyze

# Compare traditional algorithms
helpdesk-experiments --target category

# Train the production baseline bundle
helpdesk-train

# Start the API and browser UI
helpdesk-serve

# Run all quality checks
python -m ruff check src tests
python -m ruff format --check src tests
python -m mypy src
python -m pytest --cov=helpdesk_ai
```

Generated models and reports are excluded from Git. They are reproducible from `data/tickets.csv`.

## API examples

Create and analyze a ticket:

```bash
curl -X POST http://127.0.0.1:8000/api/tickets \
  -H "Content-Type: application/json" \
  -d '{"text":"I paid for Pro but my account still shows the free plan"}'
```

Ask the employee assistant:

```bash
curl -X POST http://127.0.0.1:8000/api/assistant \
  -H "Content-Type: application/json" \
  -d '{"question":"Why was ticket #1 assigned this priority?"}'
```

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Application and model readiness |
| `GET /metrics` | Prometheus metrics |
| `GET /api/model-metrics` | Held-out model evaluation |
| `POST /api/tickets` | Analyze and persist a ticket |
| `GET /api/tickets` | List recent tickets |
| `PATCH /api/tickets/{id}/status` | Update ticket workflow status |
| `POST /api/assistant` | Ask a grounded, tool-using assistant |

## Docker and PostgreSQL

After installing Docker Desktop:

```powershell
docker compose up --build
```

The application becomes available at <http://127.0.0.1:8000>. Set `POSTGRES_PASSWORD` in a local `.env` file before any non-local deployment.

## Optional learning experiments

PyTorch and Transformers are optional because their downloads are large and the main application does not require them:

```powershell
python -m pip install -e ".[deep-learning]"
python experiments/pytorch_classifier.py
python experiments/transformer_demo.py "My card was charged twice"
```

To mirror training metadata to MLflow:

```powershell
python -m pip install -e ".[mlops]"
$env:HELPDESK_MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
helpdesk-train
```

Without a tracking URI, experiments are recorded locally in `reports/generated/experiments.jsonl`.

## Project structure

```text
helpdesk-ai/
├── .github/workflows/       CI checks and container build
├── data/                    Labeled learning dataset
├── docs/                    Architecture, operations, and knowledge base
├── experiments/             Optional PyTorch and Transformer comparisons
├── src/helpdesk_ai/
│   ├── ml/                  EDA, experiments, training, inference
│   ├── rag/                 Retrieval and controlled assistant tools
│   ├── static/              Browser interface
│   ├── api.py               FastAPI endpoints
│   ├── database.py          SQLAlchemy persistence
│   └── monitoring.py        Prometheus metrics
├── tests/                   Unit and API integration tests
├── Dockerfile
├── compose.yaml
└── pyproject.toml
```

## Learning path represented

1. Python values, conditions, collections, loops, and functions
2. Git and meaningful incremental commits
3. CSV data, Pandas, statistics, EDA, and visualization
4. Text features, classification, evaluation, and model comparison
5. Optional neural-network and pretrained-Transformer experiments
6. HTTP, REST, validation, FastAPI, SQL, and persistence
7. Frontend integration and Docker packaging
8. Grounded response generation, retrieval, and agent tools
9. Testing, experiment tracking, CI/CD preparation, and monitoring

## Limitations

- The included dataset is deliberately small and synthetic. Reported metrics are educational baselines, not production guarantees.
- Suggested responses are deterministic and grounded; they are not generated by a hosted LLM unless a provider is added deliberately.
- The retriever searches whole documents. Larger knowledge bases should use chunking, embeddings, and a vector index such as pgvector.
- Authentication, organization-level authorization, rate limiting, migrations, and managed secret storage must be added before a public multi-user deployment.
- A cloud deployment requires the owner's hosting account, domain, and secrets; the repository provides portable container configuration but contains no credentials.

See [Security](docs/security.md), [Deployment](docs/deployment.md), and [Monitoring](docs/monitoring.md) before exposing the service publicly.

## License

This project is available under the [MIT License](LICENSE).
