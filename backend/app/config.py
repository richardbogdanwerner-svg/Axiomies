"""Runtime configuration for the AXIOMIES backend.

Defaults are safe: no AI provider models are allowed and the global spend cap
is 0 (fail closed) until the owner configures them.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field


def _env_int(name: str, default: int) -> int:
    return int(os.getenv(name, str(default)))


def _env_float(name: str, default: float) -> float:
    return float(os.getenv(name, str(default)))


def _env_models() -> list[dict]:
    raw = os.getenv("AXIOMIES_ALLOWED_MODELS", "[]")
    return json.loads(raw)


@dataclass
class Settings:
    database_url: str = os.getenv(
        "AXIOMIES_DATABASE_URL", "postgresql+psycopg://postgres@localhost/axiomies"
    )
    storage_dir: str = os.getenv("AXIOMIES_STORAGE_DIR", "./storage")
    access_ttl_minutes: int = _env_int("AXIOMIES_ACCESS_TTL_MINUTES", 15)
    refresh_ttl_days: int = _env_int("AXIOMIES_REFRESH_TTL_DAYS", 30)
    email_token_ttl_minutes: int = _env_int("AXIOMIES_EMAIL_TOKEN_TTL_MINUTES", 30)
    max_upload_bytes: int = _env_int("AXIOMIES_MAX_UPLOAD_BYTES", 10 * 1024 * 1024)
    context_budget_tokens: int = _env_int("AXIOMIES_CONTEXT_BUDGET_TOKENS", 8000)
    free_requests_per_month: int = _env_int("AXIOMIES_FREE_REQUESTS_PER_MONTH", 50)
    free_tokens_per_month: int = _env_int("AXIOMIES_FREE_TOKENS_PER_MONTH", 200_000)
    global_monthly_spend_cap_usd: float = _env_float(
        "AXIOMIES_GLOBAL_MONTHLY_SPEND_CAP_USD", 0.0
    )
    # Seconds before an unsettled reservation becomes ``unknown`` (fail closed).
    reservation_ttl_seconds: int = _env_int("AXIOMIES_RESERVATION_TTL_SECONDS", 300)
    # Wall-clock limit checked between stream chunks. A real adapter must also
    # set its own HTTP timeout; a blocked call cannot be interrupted here.
    provider_timeout_seconds: int = _env_int("AXIOMIES_PROVIDER_TIMEOUT_SECONDS", 60)
    # A job still ``processing`` after this lease is requeued or failed.
    job_lease_seconds: int = _env_int("AXIOMIES_JOB_LEASE_SECONDS", 600)
    max_job_attempts: int = _env_int("AXIOMIES_MAX_JOB_ATTEMPTS", 3)
    allowed_models: list[dict] = field(default_factory=_env_models)
    # OPEN-05 retention values approved by the owner on 2026-12-31.
    purge_after_days: int = 30
    backup_retention_days: int = 35
    log_retention_days: int = 30
    audit_retention_days: int = 90
    # OPEN-06 hosting direction approved by the owner on 2026-12-31.
    target_region: str = "singapore"
    monthly_infra_budget_usd: float = 100.0


def default_settings() -> Settings:
    return Settings()
