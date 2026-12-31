"""Server-authoritative usage, reservations, limits, and spend cap."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from .deps import ApiError
from .models import UsageEvent, User


def month_period(now: datetime | None = None) -> tuple[datetime, datetime]:
    now = now or datetime.now(timezone.utc)
    start = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    if now.month == 12:
        end = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)
    return start, end


def usage_totals(db: Session, user_id: str) -> dict:
    start, end = month_period()
    rows = (
        db.query(UsageEvent)
        .filter(
            UsageEvent.user_id == user_id,
            UsageEvent.created_at >= start,
            UsageEvent.created_at < end,
        )
        .all()
    )
    requests_used = len(rows)
    settled = [r for r in rows if r.status == "settled"]
    input_tokens = sum(r.input_tokens for r in settled)
    output_tokens = sum(r.output_tokens for r in settled)
    return {
        "requests_used": requests_used,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


def cost_for(model: dict, input_tokens: int, output_tokens: int) -> float:
    input_price = float(model.get("input_price_per_mtok", 0.0))
    output_price = float(model.get("output_price_per_mtok", 0.0))
    return (input_tokens / 1_000_000.0) * input_price + (output_tokens / 1_000_000.0) * output_price


def check_limits(db: Session, user_id: str, settings, model: dict, input_tokens: int, max_output_tokens: int) -> float:
    """Fail closed before any provider call. Returns the authorized cost estimate."""
    totals = usage_totals(db, user_id)
    start, end = month_period()
    if totals["requests_used"] >= settings.free_requests_per_month:
        raise ApiError(
            429,
            "limit_reached",
            "You reached your request limit for this period.",
            {"reason": "requests", "reset_at": end.isoformat()},
        )
    used_tokens = totals["input_tokens"] + totals["output_tokens"]
    if used_tokens + input_tokens > settings.free_tokens_per_month:
        raise ApiError(
            429,
            "limit_reached",
            "You reached your token limit for this period.",
            {"reason": "tokens", "reset_at": end.isoformat()},
        )
    estimated_cost = cost_for(model, input_tokens, max_output_tokens or input_tokens)
    spent = (
        db.query(func.coalesce(func.sum(UsageEvent.cost_usd), 0.0))
        .filter(UsageEvent.created_at >= start, UsageEvent.created_at < end)
        .scalar()
        or 0.0
    )
    if settings.global_monthly_spend_cap_usd <= 0 or spent + estimated_cost > settings.global_monthly_spend_cap_usd:
        # OPS-02: fail closed with an honest service-unavailable state.
        raise ApiError(503, "service_unavailable", "AI features are not available right now.")
    return estimated_cost


def reserve_usage(
    db: Session, user_id: str, kind: str, settings, model: dict, input_tokens: int, max_output_tokens: int
) -> UsageEvent:
    estimated_cost = check_limits(db, user_id, settings, model, input_tokens, max_output_tokens)
    event = UsageEvent(
        user_id=user_id,
        kind=kind,
        status="reserved",
        input_tokens=0,
        output_tokens=0,
        cost_usd=estimated_cost,
    )
    db.add(event)
    db.flush()
    return event


def settle_usage(
    db: Session, event: UsageEvent | None, model: dict, input_tokens: int, output_tokens: int
) -> None:
    if event is None:
        return
    event.input_tokens = input_tokens
    event.output_tokens = output_tokens
    event.cost_usd = cost_for(model, input_tokens, output_tokens)
    event.status = "settled"
    db.flush()
