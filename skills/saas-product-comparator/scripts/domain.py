"""Saas Product Comparator — domain rule pack for SaaS product customer account records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'saas-product-comparator', 'domain': 'SaaS product', 'entity': 'customer account', 'required': ['account', 'plan', 'seats', 'renewal_at'], 'metrics': ['nrr', 'activation_rate', 'support_tickets'], 'risks': ['churn signal', 'seat waste'], 'algorithm': 'compare', 'key': 'account', 'group': 'plan'}
THRESHOLDS = {'nrr_watch': 1.0, 'nrr_breach': 0.9, 'activation_watch': 0.6, 'activation_breach': 0.4, 'tickets_watch': 5, 'tickets_breach': 15, 'seat_utilisation_floor': 0.5, 'renewal_watch_days': 30}
VOCAB = {'plans': ['trial', 'starter', 'growth', 'enterprise'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
# Algorithm-specific weights: the compare task values these signals differently
# from sibling tasks, so scores/severities are not interchangeable.
WEIGHTS = {'completeness': 40, 'metrics': 40, 'risk': 20}
TASK_PROFILE = {'decision': 'key-based diff; unkeyed rows reported, never matched by guess', 'contract': ['added', 'removed', 'changed', 'unchanged'], 'checkpoint': 'reviewer confirms removals are real, not export gaps'}


def is_blank(value):
    return value in (None, "", [], {})


def missing_fields(record):
    """Required fields that are absent/blank. Never invents a value."""
    if not isinstance(record, dict):
        return list(SPEC["required"])
    return [f for f in SPEC["required"] if is_blank(record.get(f))]


def as_number(value):
    """float(value) for real numbers/numeric strings, else None (bool excluded)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.strip().replace(",", ""))
        except ValueError:
            return None
    return None


def count_of(value):
    """Count for list-or-number fields (e.g. documents received/missing)."""
    if isinstance(value, list):
        return len(value)
    number = as_number(value)
    return int(number) if number is not None else None


def risk_hits(record):
    text = " ".join(str(v) for v in record.values()).lower() if isinstance(record, dict) else ""
    return [risk for risk in SPEC["risks"] if risk in text]


def _rate(value):
    number = as_number(value)
    if number is None:
        return None
    return number / 100 if number > 1 else number


def domain_findings(record):
    """Account rules: plan, seats, activation, renewal pressure."""
    findings = []
    plan = str(record.get("plan", "")).strip().lower()
    if plan and plan not in VOCAB["plans"]:
        findings.append((2, f"unknown plan '{plan}' - billing tier cannot be trusted"))
    renewal = str(record.get("renewal_at", ""))
    if renewal and not re.match(VOCAB["date_pattern"], renewal):
        findings.append((2, "renewal_at is not YYYY-MM-DD, renewals will not sort"))
    seats = as_number(record.get("seats"))
    if seats is not None and (seats <= 0 or seats != int(seats)):
        findings.append((3, f"seats is {seats:g} - not a positive whole number"))
    active = as_number(record.get("active_seats"))
    if seats and active is not None:
        utilisation = active / seats
        if utilisation < THRESHOLDS["seat_utilisation_floor"]:
            findings.append((2, f"only {utilisation:.0%} of purchased seats are active - renewal will shrink"))
    nrr = as_number(record.get("nrr"))
    if nrr is not None:
        ratio = nrr / 100 if nrr > 3 else nrr
        if ratio < THRESHOLDS["nrr_breach"]:
            findings.append((3, f"net revenue retention {ratio:.0%} - the account is shrinking"))
        elif ratio < THRESHOLDS["nrr_watch"]:
            findings.append((1, f"net revenue retention {ratio:.0%} below 100%"))
    activation = _rate(record.get("activation_rate"))
    if activation is not None:
        if activation < THRESHOLDS["activation_breach"]:
            findings.append((3, f"activation {activation:.0%} - users never reached first value"))
        elif activation < THRESHOLDS["activation_watch"]:
            findings.append((1, f"activation {activation:.0%} below watch level"))
    tickets = as_number(record.get("support_tickets"))
    if tickets is not None:
        if tickets > THRESHOLDS["tickets_breach"]:
            findings.append((2, f"{tickets:g} open support tickets - a struggling account"))
        elif tickets > THRESHOLDS["tickets_watch"]:
            findings.append((1, f"{tickets:g} open support tickets above watch level"))
    days = as_number(record.get("days_to_renewal"))
    if days is not None:
        if days < 0 and plan not in ("", "trial"):
            findings.append((3, "renewal date has passed on a paid plan - lapsed or unbilled"))
        elif 0 <= days <= THRESHOLDS["renewal_watch_days"] and activation is not None \
                and activation < THRESHOLDS["activation_watch"]:
            findings.append((2, f"renewal in {days:g} days with weak activation - save play needed"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "nrr":
        ratio = value / 100 if value > 3 else value
        return "breach" if ratio < THRESHOLDS["nrr_breach"] else \
               "watch" if ratio < THRESHOLDS["nrr_watch"] else "ok"
    if metric == "activation_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["activation_breach"] else \
               "watch" if rate < THRESHOLDS["activation_watch"] else "ok"
    if metric == "support_tickets":
        return "breach" if value > THRESHOLDS["tickets_breach"] else \
               "watch" if value > THRESHOLDS["tickets_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one customer account record.

    0 clean, 1 watch, 2 at risk, 3 blocked. Reasons are explainable strings
    a human can act on; missing data raises severity, it is never filled in.
    """
    if not isinstance(record, dict):
        return 3, ["record is not an object"]
    severity, reasons = 0, []
    missing = missing_fields(record)
    if missing:
        severity = max(severity, 2)
        reasons.append("missing required: " + ", ".join(missing))
    for level, reason in domain_findings(record):
        severity = max(severity, level)
        reasons.append(reason)
    for risk in risk_hits(record):
        severity = max(severity, 2)
        reasons.append("risk phrase present: " + risk)
    if not reasons:
        reasons.append("complete record, no SaaS product rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using SaaS product thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
