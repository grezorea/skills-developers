"""Devops Team Comparator — domain rule pack for DevOps team service records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'devops-team-comparator', 'domain': 'DevOps team', 'entity': 'service', 'required': ['service', 'environment', 'deploys_week', 'error_rate'], 'metrics': ['mttr', 'change_failure_rate', 'uptime'], 'risks': ['alert fatigue', 'rollback missing'], 'algorithm': 'compare', 'key': 'service', 'group': 'environment'}
THRESHOLDS = {'error_rate_watch': 0.01, 'error_rate_breach': 0.05, 'mttr_watch_minutes': 60, 'mttr_breach_minutes': 240, 'change_failure_watch': 0.15, 'change_failure_breach': 0.3, 'uptime_watch': 0.995, 'uptime_breach': 0.99}
VOCAB = {'environments': ['production', 'staging', 'development', 'test']}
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
    """Service rules: environment, error budget, recovery, rollback."""
    findings = []
    env = str(record.get("environment", "")).strip().lower()
    if env and env not in VOCAB["environments"]:
        findings.append((2, f"unknown environment '{env}' - metrics cannot be trusted by tier"))
    error_rate = _rate(record.get("error_rate"))
    if error_rate is not None:
        if error_rate > THRESHOLDS["error_rate_breach"]:
            level = 3 if env == "production" else 2
            findings.append((level, f"error rate {error_rate:.1%} - users are hitting failures"))
        elif error_rate > THRESHOLDS["error_rate_watch"]:
            findings.append((1, f"error rate {error_rate:.1%} above watch level"))
    mttr = as_number(record.get("mttr"))
    if mttr is not None:
        if mttr > THRESHOLDS["mttr_breach_minutes"]:
            findings.append((3, f"MTTR {mttr:g} minutes - incidents outlast the rota"))
        elif mttr > THRESHOLDS["mttr_watch_minutes"]:
            findings.append((1, f"MTTR {mttr:g} minutes above watch level"))
    change_failure = _rate(record.get("change_failure_rate"))
    if change_failure is not None:
        if change_failure > THRESHOLDS["change_failure_breach"]:
            findings.append((3, f"change failure rate {change_failure:.0%} - deploys cause the incidents"))
        elif change_failure > THRESHOLDS["change_failure_watch"]:
            findings.append((1, f"change failure rate {change_failure:.0%} above watch level"))
    uptime = _rate(record.get("uptime"))
    if uptime is not None:
        if uptime < THRESHOLDS["uptime_breach"]:
            findings.append((3, f"uptime {uptime:.2%} below the SLO floor"))
        elif uptime < THRESHOLDS["uptime_watch"]:
            findings.append((1, f"uptime {uptime:.2%} eating the error budget"))
    if env == "production" and record.get("rollback_plan") not in (True, "true", "yes", "documented", "tested"):
        findings.append((3, "production service without a recorded rollback plan - blocked for release"))
    deploys = as_number(record.get("deploys_week"))
    if deploys is not None and deploys < 0:
        findings.append((2, "deploys_week is negative - export defect"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "mttr":
        return "breach" if value > THRESHOLDS["mttr_breach_minutes"] else \
               "watch" if value > THRESHOLDS["mttr_watch_minutes"] else "ok"
    if metric == "change_failure_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["change_failure_breach"] else \
               "watch" if rate > THRESHOLDS["change_failure_watch"] else "ok"
    if metric == "uptime":
        rate = value / 100 if value > 1 else value
        return "breach" if rate < THRESHOLDS["uptime_breach"] else \
               "watch" if rate < THRESHOLDS["uptime_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one service record.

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
        reasons.append("complete record, no DevOps team rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using DevOps team thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
