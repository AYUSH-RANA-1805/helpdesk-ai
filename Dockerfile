FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system helpdesk && adduser --system --ingroup helpdesk helpdesk

COPY pyproject.toml README.md ./
COPY src ./src
COPY data ./data
COPY docs/knowledge_base ./docs/knowledge_base

RUN python -m pip install --upgrade pip && python -m pip install .

RUN mkdir -p /app/artifacts/models && chown -R helpdesk:helpdesk /app
USER helpdesk

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["helpdesk-serve"]
