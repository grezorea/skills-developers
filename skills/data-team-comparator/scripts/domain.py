"""Data Team Comparator — domain rule pack for data team dataset records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'data-team-comparator', 'domain': 'data team', 'entity': 'dataset', 'required': ['dataset', 'owner', 'freshness_hours', 'rows'], 'metrics': ['freshness', 'null_rate', 'schema_drift'], 'risks': ['stale pipeline', 'pii exposure'], 'algorithm': 'compare', 'key': 'dataset', 'group': 'owner'}
THRESHOLDS = {'freshness_watch_hours': 24, 'freshness_breach_hours': 72, 'null_rate_watch': 0.05, 'null_rate_breach': 0.2, 'schema_drift_watch': 1, 'schema_drift_breach': 3}
VOCAB = {'pii_classes': ['none', 'internal', 'confidential', 'restricted']}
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
    """Dataset rules: load freshness, nulls, schema drift, PII class."""
    findings = []
    hours = as_number(record.get("freshness_hours"))
    if hours is not None:
        if hours < 0:
            findings.append((2, "freshness_hours is negative - export defect"))
        elif hours > THRESHOLDS["freshness_breach_hours"]:
            findings.append((3, f"last load {hours:g}h ago - consumers are reading stale data"))
        elif hours > THRESHOLDS["freshness_watch_hours"]:
            findings.append((1, f"last load {hours:g}h ago - freshness slipping"))
    freshness = as_number(record.get("freshness"))
    if freshness is not None and hours is not None and abs(freshness - hours) > 1:
        findings.append((2, "freshness metric disagrees with freshness_hours"))
    null_rate = _rate(record.get("null_rate"))
    if null_rate is not None:
        if null_rate > THRESHOLDS["null_rate_breach"]:
            findings.append((3, f"null rate {null_rate:.0%} - a source field stopped arriving"))
        elif null_rate > THRESHOLDS["null_rate_watch"]:
            findings.append((1, f"null rate {null_rate:.0%} above watch level"))
    drift = as_number(record.get("schema_drift"))
    if drift is not None:
        if drift >= THRESHOLDS["schema_drift_breach"]:
            findings.append((3, f"{drift:g} drifted columns - downstream contracts break"))
        elif drift >= THRESHOLDS["schema_drift_watch"]:
            findings.append((1, f"{drift:g} drifted column(s) need a contract update"))
    rows = as_number(record.get("rows"))
    if rows is not None and rows <= 0:
        findings.append((3, "row count is zero or negative - the load failed or truncated"))
    pii = str(record.get("pii_class", "")).strip().lower()
    if pii:
        if pii not in VOCAB["pii_classes"]:
            findings.append((2, f"unknown pii_class '{pii}'"))
        elif pii == "restricted" and record.get("masking") not in (True, "true", "yes", "applied"):
            findings.append((3, "restricted PII dataset without masking recorded - do not share"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "freshness":
        return "breach" if value > THRESHOLDS["freshness_breach_hours"] else \
               "watch" if value > THRESHOLDS["freshness_watch_hours"] else "ok"
    if metric == "null_rate":
        rate = value / 100 if value > 1 else value
        return "breach" if rate > THRESHOLDS["null_rate_breach"] else \
               "watch" if rate > THRESHOLDS["null_rate_watch"] else "ok"
    if metric == "schema_drift":
        return "breach" if value >= THRESHOLDS["schema_drift_breach"] else \
               "watch" if value >= THRESHOLDS["schema_drift_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one dataset record.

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
        reasons.append("complete record, no data team rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using data team thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
