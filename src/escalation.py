"""Deterministic escalation routing and audit records."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

DEFAULT_TZ = "Asia/Kolkata"
HIGH_RISK = {
    "account compromise": ["account compromised", "account hacked", "someone accessed my account", "unauthorized login"],
    "duplicate payment": ["duplicate payment", "charged twice", "paid twice", "double charged"],
    "legal threat": ["legal action", "lawyer", "sue you", "court case", "legal notice"],
}

def _contains_any(text, phrases):
    lowered = text.casefold()
    return any(p in lowered for p in phrases)

def is_business_hours(now=None, timezone=DEFAULT_TZ, start=time(9, 0), end=time(18, 0)):
    now = now or datetime.now(ZoneInfo(timezone))
    if now.tzinfo is None:
        now = now.replace(tzinfo=ZoneInfo(timezone))
    local = now.astimezone(ZoneInfo(timezone))
    return local.weekday() < 5 and start <= local.time().replace(tzinfo=None) < end

def next_business_open(now=None, timezone=DEFAULT_TZ, start=time(9, 0)):
    now = now or datetime.now(ZoneInfo(timezone))
    zone = ZoneInfo(timezone)
    if now.tzinfo is None:
        now = now.replace(tzinfo=zone)
    local = now.astimezone(zone)
    candidate = local.replace(hour=start.hour, minute=start.minute, second=0, microsecond=0)
    if local.weekday() < 5 and local.time().replace(tzinfo=None) < start:
        return candidate
    candidate += timedelta(days=1)
    while candidate.weekday() >= 5:
        candidate += timedelta(days=1)
    return candidate

def evaluate_escalation(message, sentiment, conversation_started_at, now=None, timezone=DEFAULT_TZ):
    now = now or datetime.now(ZoneInfo(timezone))
    combined = str(message)
    for reason, phrases in HIGH_RISK.items():
        if _contains_any(combined, phrases):
            return {"escalate": True, "reason": reason, "condition": "high_risk_keyword", "queue": "priority_human_review"}
    if sentiment.label in {"urgent", "sarcastic"} and not is_business_hours(now, timezone):
        return {"escalate": True, "reason": "urgent complaint outside business hours", "condition": "after_hours_urgent", "queue": "on_call"}
    if sentiment.label in {"negative", "frustrated", "sarcastic"}:
        if conversation_started_at is not None:
            started = conversation_started_at
            if started.tzinfo is None:
                started = started.replace(tzinfo=ZoneInfo(timezone))
            elapsed = now - started
            if elapsed >= timedelta(minutes=15):
                return {"escalate": True, "reason": "negative conversation unresolved for over 15 minutes", "condition": "negative_timeout_15m", "queue": "priority_human_review"}
        if not is_business_hours(now, timezone):
            return {"escalate": False, "reason": "normal complaint outside business hours", "condition": "schedule_next_working_day", "queue": "next_business_day", "scheduled_for": next_business_open(now, timezone).isoformat()}
    return {"escalate": False, "reason": "", "condition": "no_escalation_rule_matched", "queue": "standard_support"}

def create_escalation_record(decision, conversation_summary, now=None):
    if not decision.get("escalate"):
        return None
    now = now or datetime.now(ZoneInfo(DEFAULT_TZ))
    return {
        "created_at": now.isoformat(),
        "reason": decision["reason"],
        "activated_condition": decision["condition"],
        "queue": decision["queue"],
        "conversation_summary": conversation_summary[:1000],
    }
