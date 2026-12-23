"""Qa Team Comparator — domain rule pack for QA team test suite records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'qa-team-comparator', 'domain': 'QA team', 'entity': 'test suite', 'required': ['suite', 'cases', 'pass_rate', 'flaky_rate'], 'metrics': ['coverage', 'flaky_rate', 'escape_rate'], 'risks': ['flaky tests', 'untested release'], 'algorithm': 'compare', 'key': 'suite', 'group': 'area'}
THRESHOLDS = {'pass_rate_watch': 0.95, 'pass_rate_breach': 0.85, 'flaky_watch': 0.02, 'flaky_breach': 0.05, 'coverage_watch': 0.7, 'coverage_breach': 0.5, 'escape_watch': 0.02, 'escape_breach': 0.05}
VOCAB = {'suite_types': ['unit', 'integration', 'e2e', 'contract', 'performance', 'security']}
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
    """Test-suite rules: pass signal, flakiness, coverage, escapes."""
    findings = []
    suite_type = str(record.get("suite_type", "")).strip().lower()
    if suite_type and suite_type not in VOCAB["suite_types"]:
        findings.append((2, f"unknown suite_type '{suite_type}'"))
    cases = as_number(record.get("cases"))
    if cases is not None and cases <= 0:
        findings.append((3, "suite has zero cases - it tests nothing and must not gate a release"))
    pass_rate = _rate(record.get("pass_rate"))
    if pass_rate is not None:
        if pass_rate < THRESHOLDS["pass_rate_breach"]:
            findings.append((3, f"pass rate {pass_rate:.0%} - the build signal is red by default"))
        elif pass_rate < THRESHOLDS["pass_rate_watch"]:
            findings.append((1, f"pass rate {pass_rate:.0%} below watch level"))
    flaky = _rate(record.get("flaky_rate"))
    if flaky is not None:
        if flaky > THRESHOLDS["flaky_breach"]:
            findings.append((3, f"flaky rate {flaky:.1%} - failures get re-run instead of fixed"))
        elif flaky > THRESHOLDS["flaky_watch"]:
            findings.append((1, f"flaky rate {flaky:.1%} above watch level"))
    if pass_rate is not None and flaky is not None and pass_rate + flaky > 1.001:
        findings.append((2, "pass_rate plus flaky_rate exceeds 100% - export inconsistency"))
    coverage = _rate(record.get("coverage"))
    if coverage is not None:
        if coverage < THRESHOLDS["coverage_breach"]:
            findings.append((3, f"coverage {coverage:.0%} - whole paths are untested"))
        elif coverage < THRESHOLDS["coverage_watch"]:
            findings.append((1, f"coverage {coverage:.0%} below watch level"))
    escape = _rate(record.get("escape_rate"))
    if escape is not None:
        if escape > THRESHOLDS["escape_breach"]:
            findings.append((3, f"escape rate {escape:.1%} - defects reach users despite the suite"))
        elif escape > THRESHOLDS["escape_watch"]:
            findings.append((1, f"escape rate {escape:.1%} above watch level"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    rate = value / 100 if value > 1 else value
    if metric == "coverage":
        return "breach" if rate < THRESHOLDS["coverage_breach"] else \
               "watch" if rate < THRESHOLDS["coverage_watch"] else "ok"
    if metric == "flaky_rate":
        return "breach" if rate > THRESHOLDS["flaky_breach"] else \
               "watch" if rate > THRESHOLDS["flaky_watch"] else "ok"
    if metric == "escape_rate":
        return "breach" if rate > THRESHOLDS["escape_breach"] else \
               "watch" if rate > THRESHOLDS["escape_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one test suite record.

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
        reasons.append("complete record, no QA team rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using QA team thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
