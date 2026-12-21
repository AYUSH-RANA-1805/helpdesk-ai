"""Environment-driven configuration for HelpDesk AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Application settings with safe local defaults."""

    database_url: str = os.getenv("HELPDESK_DATABASE_URL", "sqlite:///./helpdesk.db")
    model_dir: Path = Path(os.getenv("HELPDESK_MODEL_DIR", "artifacts/models"))
    dataset_path: Path = Path(os.getenv("HELPDESK_DATASET_PATH", "data/tickets.csv"))
    docs_dir: Path = Path(os.getenv("HELPDESK_DOCS_DIR", "docs/knowledge_base"))
    log_level: str = os.getenv("HELPDESK_LOG_LEVEL", "INFO")


settings = Settings()
