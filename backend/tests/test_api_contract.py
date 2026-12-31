"""API contract validation: every route listed in the Phase 1 contract exists.

The contract is the list of ``- `METHOD /v1/...`` entries in
docs/phase-1/API_CONTRACT.md. Path parameter names are normalized because the
contract uses descriptive names and the code uses ``{id}``-style names.
"""
import re
from pathlib import Path

from fastapi import FastAPI

from app import (
    account_routes,
    auth_routes,
    chat_routes,
    document_routes,
    jobs,
    note_routes,
    study_routes,
)

CONTRACT = Path(__file__).resolve().parents[2] / "docs" / "phase-1" / "API_CONTRACT.md"
METHODS = ("GET", "POST", "PATCH", "PUT", "DELETE")


def normalized(path: str) -> str:
    return re.sub(r"\{[^}]+\}", "{id}", path)


def implemented_routes() -> set[tuple[str, str]]:
    app = FastAPI()
    for module in (auth_routes, account_routes, document_routes, note_routes, study_routes, chat_routes, jobs):
        app.include_router(module.router)
    spec = app.openapi()
    found = set()
    for path, operations in spec["paths"].items():
        for method in operations:
            if method.upper() in METHODS:
                found.add((method.upper(), normalized(path)))
    return found


def contract_routes() -> set[tuple[str, str]]:
    found = set()
    for line in CONTRACT.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^- `(GET|POST|PATCH|PUT|DELETE) (/v1/[^`]+)`", line)
        if match:
            found.add((match.group(1), normalized(match.group(2))))
    return found


def test_every_contract_route_is_implemented():
    contract = contract_routes()
    assert len(contract) == 50
    missing = contract - implemented_routes()
    assert missing == set()


def test_only_known_extra_route_exists():
    extra = implemented_routes() - contract_routes()
    # Resend verification is required by the UX docs but is not in the contract list.
    assert extra == {("POST", "/v1/auth/resend-verification")}
