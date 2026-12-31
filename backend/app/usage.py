"""Server-authoritative usage, reservations, limits, and spend cap.

Concurrency model (PostgreSQL, READ COMMITTED):
- Every reservation takes a transaction-scoped row lock on the global
  ``billing_periods`` row for the current month, then on the user's
  ``usage_periods`` row. Rows are created with INSERT ... ON CONFLICT DO
  NOTHING before locking. The global lock serializes cap checks across all
  users; the user lock serializes per-user limit checks and settlement of
  that user's reservations. Lock order is always global -> user.
- Limits and the cap are summed from ``usage_events`` while the locks are
  held, and the reserved event is inserted in the same transaction. The locks
  are released on commit or rollback, so a crash cannot leave a held lock.
- A reserved event carries estimated input tokens, the authorized maximum
  output tokens, and the authorized cost. Settlement replaces them with
  actual values once, under a row lock on the event. Repeated settlement is
  a no-op.
- Event status:
  - ``reserved``: call may be in flight; counted at the authorized estimate.
  - ``settled``: provider usage known; counted at actual values.
  - ``unknown``: outcome not known (provider error, timeout, disconnect,
    crash, or lease expiry). Keeps the authorized estimate and stays counted.
    This fails closed: an unknown provider charge is never treated as free.
  - ``released``: no provider call was made (or the provider was never
    configured). Not counted.

Limits on what this guarantees:
- The cap is enforced on authorized estimates. If a provider reports actual
  usage above the estimate, the recorded cost can exceed the cap by at most
  that difference until the next reservation check. Estimates must stay at or
  above real prices for the cap to be a hard bound.
- Concurrent settlements can lower or raise recorded cost after a reservation
  check; only the next reservation sees the new value.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from .deps import ApiError
from .models import BillingPeriod, UsageEvent, UsagePeriod
from .security import utcnow


def month_period(now: datetime | None = None) -> tuple[datetime, datetime]:
    now = now or utcnow()
    start = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    if now.month == 12:
        end = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
    else:
        end = datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)
    return start, end


def _counted_events(db: Session, start: datetime, end: datetime, user_id: str | None = None):
    query = db.query(UsageEvent).filter(
        UsageEvent.created_at >= start,
        UsageEvent.created_at < end,
        UsageEvent.status != "released",
    )
    if user_id is not None:
        query = query.filter(UsageEvent.user_id == user_id)
    return query


def usage_totals(db: Session, user_id: str, now: datetime | None = None) -> dict:
    start, end = month_period(now)
    rows = _counted_events(db, start, end, user_id).all()
    return {
        "requests_used": len(rows),
        "input_tokens": sum(r.input_tokens for r in rows),
        "output_tokens": sum(r.output_tokens for r in rows),
        "cost_usd": sum(r.cost_usd for r in rows),
    }


def cost_for(model: dict, input_tokens: int, output_tokens: int) -> float:
    input_price = float(model.get("input_price_per_mtok", 0.0))
    output_price = float(model.get("output_price_per_mtok", 0.0))
    return (input_tokens / 1_000_000.0) * input_price + (output_tokens / 1_000_000.0) * output_price


def _lock_billing_period(db: Session, start: datetime) -> None:
    db.execute(
        pg_insert(BillingPeriod).values(period_start=start).on_conflict_do_nothing(
            index_elements=[BillingPeriod.period_start]
        )
    )
    db.execute(
        select(BillingPeriod).where(BillingPeriod.period_start == start).with_for_update()
    )


def _lock_usage_period(db: Session, user_id: str, start: datetime) -> None:
    db.execute(
        pg_insert(UsagePeriod)
        .values(user_id=user_id, period_start=start)
        .on_conflict_do_nothing(index_elements=[UsagePeriod.user_id, UsagePeriod.period_start])
    )
    db.execute(
        select(UsagePeriod)
        .where(UsagePeriod.user_id == user_id, UsagePeriod.period_start == start)
        .with_for_update()
    )


def _locked_event(db: Session, event: UsageEvent | str | None) -> UsageEvent | None:
    if event is None:
        return None
    event_id = event if isinstance(event, str) else event.id
    return db.execute(
        select(UsageEvent).where(UsageEvent.id == event_id).with_for_update()
    ).scalar_one_or_none()


def expire_stale_reservations(
    db: Session, now: datetime | None = None, user_id: str | None = None
) -> int:
    """Move stale ``reserved`` rows to ``unknown`` while keeping their estimate.

    Runs in its own short transaction so the expiry survives a later rollback
    (for example, when the same request is then rejected by a limit). Uses
    ``SKIP LOCKED`` so a reservation that is settling right now is skipped.
    """
    now = now or utcnow()
    engine = db.get_bind()
    with Session(engine) as sweep:
        query = select(UsageEvent).where(
            UsageEvent.status == "reserved", UsageEvent.expires_at <= now
        )
        if user_id is not None:
            query = query.filter(UsageEvent.user_id == user_id)
        rows = sweep.execute(query.with_for_update(skip_locked=True)).scalars().all()
        for row in rows:
            row.status = "unknown"
            row.unknown_at = now
        sweep.commit()
        return len(rows)


def reserve_usage(
    db: Session,
    user_id: str,
    kind: str,
    settings,
    model: dict,
    input_tokens: int,
    max_output_tokens: int,
    now: datetime | None = None,
) -> UsageEvent:
    """Atomically check limits and the global cap, then reserve usage.

    Must run in a transaction that the caller commits. The lock rows stay
    locked until that commit or rollback.
    """
    now = now or utcnow()
    start, end = month_period(now)
    authorized_output = max(0, int(max_output_tokens or input_tokens))

    # Serialize the check-and-insert across all users (global cap), then per user.
    _lock_billing_period(db, start)
    _lock_usage_period(db, user_id, start)
    expire_stale_reservations(db, now, user_id=user_id)

    totals = usage_totals(db, user_id, now)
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

    estimated_cost = cost_for(model, input_tokens, authorized_output)
    spent = (
        db.query(func.coalesce(func.sum(UsageEvent.cost_usd), 0.0))
        .filter(
            UsageEvent.created_at >= start,
            UsageEvent.created_at < end,
            UsageEvent.status != "released",
        )
        .scalar()
        or 0.0
    )
    if settings.global_monthly_spend_cap_usd <= 0 or spent + estimated_cost > settings.global_monthly_spend_cap_usd + 1e-9:
        # OPS-02: fail closed with an honest service-unavailable state.
        raise ApiError(503, "service_unavailable", "AI features are not available right now.")

    event = UsageEvent(
        user_id=user_id,
        kind=kind,
        status="reserved",
        input_tokens=input_tokens,
        output_tokens=authorized_output,
        cost_usd=estimated_cost,
        expires_at=now + timedelta(seconds=settings.reservation_ttl_seconds),
    )
    db.add(event)
    db.flush()
    return event


def settle_usage(
    db: Session,
    event: UsageEvent | str | None,
    model: dict,
    input_tokens: int,
    output_tokens: int,
    now: datetime | None = None,
) -> bool:
    """Record actual usage once. Returns True when this call settled the row."""
    row = _locked_event(db, event)
    if row is None or row.status in ("settled", "released"):
        return False
    row.input_tokens = input_tokens
    row.output_tokens = output_tokens
    row.cost_usd = cost_for(model, input_tokens, output_tokens)
    row.status = "settled"
    row.settled_at = now or utcnow()
    db.flush()
    return True


def mark_usage_unknown(
    db: Session, event: UsageEvent | str | None, now: datetime | None = None
) -> bool:
    """Fail closed: the provider may have charged, so keep the estimate."""
    row = _locked_event(db, event)
    if row is None or row.status != "reserved":
        return False
    row.status = "unknown"
    row.unknown_at = now or utcnow()
    db.flush()
    return True


def release_usage(
    db: Session, event: UsageEvent | str | None, now: datetime | None = None
) -> bool:
    """Release a reservation when no provider call was made."""
    row = _locked_event(db, event)
    if row is None or row.status != "reserved":
        return False
    row.status = "released"
    row.input_tokens = 0
    row.output_tokens = 0
    row.cost_usd = 0.0
    row.settled_at = now or utcnow()
    db.flush()
    return True
