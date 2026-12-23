"""Security Team Comparator — domain rule pack for security team security finding records.

Real domain rules live here, separate from the compare engine: field specs,
thresholds, vocabulary and cross-field consistency checks. Changing a
threshold here changes behaviour everywhere; nothing is hard-coded in the CLI.
"""
import re

SPEC = {'name': 'security-team-comparator', 'domain': 'security team', 'entity': 'security finding', 'required': ['finding', 'severity', 'asset', 'due'], 'metrics': ['open_critical', 'mean_time_fix', 'repeat_findings'], 'risks': ['unpatched critical', 'access overreach'], 'algorithm': 'compare', 'key': 'finding', 'group': 'severity'}
THRESHOLDS = {'open_critical_watch': 1, 'open_critical_breach': 5, 'mean_time_fix_watch_days': 30, 'mean_time_fix_breach_days': 90, 'repeat_watch': 2, 'repeat_breach': 5}
VOCAB = {'severities': ['critical', 'high', 'medium', 'low', 'info'], 'statuses': ['open', 'in-progress', 'resolved', 'accepted-risk'], 'date_pattern': '^\\d{4}-\\d{2}-\\d{2}$'}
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


def domain_findings(record):
    """Finding rules: severity, due date, exposure accumulation, repeats."""
    findings = []
    severity = str(record.get("severity", "")).strip().lower()
    if severity and severity not in VOCAB["severities"]:
        findings.append((2, f"unknown severity '{severity}' - triage cannot rank it"))
    status = str(record.get("status", "")).strip().lower()
    if status and status not in VOCAB["statuses"]:
        findings.append((2, f"unknown status '{status}'"))
    due = str(record.get("due", ""))
    if due and not re.match(VOCAB["date_pattern"], due):
        findings.append((2, "due is not YYYY-MM-DD, the remediation queue will not sort"))
    overdue = as_number(record.get("days_overdue"))
    if severity == "critical" and status in ("open", "in-progress", ""):
        if overdue is not None and overdue > 0:
            findings.append((3, f"critical finding {overdue:g} days past due and still open - patch or formally accept"))
        elif status == "open":
            findings.append((2, "critical finding still open - confirm the patch date"))
    if status == "accepted-risk" and not str(record.get("approver", "")).strip():
        findings.append((3, "accepted-risk without a named approver is not an acceptance"))
    open_critical = as_number(record.get("open_critical"))
    if open_critical is not None:
        if open_critical >= THRESHOLDS["open_critical_breach"]:
            findings.append((3, f"{open_critical:g} open criticals - exposure is accumulating"))
        elif open_critical >= THRESHOLDS["open_critical_watch"]:
            findings.append((1, f"{open_critical:g} open critical(s) need patch dates"))
    mean_fix = as_number(record.get("mean_time_fix"))
    if mean_fix is not None:
        if mean_fix > THRESHOLDS["mean_time_fix_breach_days"]:
            findings.append((3, f"mean time to fix {mean_fix:g} days - remediation capacity is the bottleneck"))
        elif mean_fix > THRESHOLDS["mean_time_fix_watch_days"]:
            findings.append((1, f"mean time to fix {mean_fix:g} days above watch level"))
    repeat = as_number(record.get("repeat_findings"))
    if repeat is not None:
        if repeat >= THRESHOLDS["repeat_breach"]:
            findings.append((3, f"{repeat:g} repeat findings - fixes are not sticking"))
        elif repeat >= THRESHOLDS["repeat_watch"]:
            findings.append((1, f"{repeat:g} repeat findings - check the root cause"))
    return findings


def verdict_for(metric, value):
    if value is None:
        return "unknown"
    if metric == "open_critical":
        return "breach" if value >= THRESHOLDS["open_critical_breach"] else \
               "watch" if value >= THRESHOLDS["open_critical_watch"] else "ok"
    if metric == "mean_time_fix":
        return "breach" if value > THRESHOLDS["mean_time_fix_breach_days"] else \
               "watch" if value > THRESHOLDS["mean_time_fix_watch_days"] else "ok"
    if metric == "repeat_findings":
        return "breach" if value >= THRESHOLDS["repeat_breach"] else \
               "watch" if value >= THRESHOLDS["repeat_watch"] else "ok"
    return "ok"


def assess(record):
    """Return (severity 0-3, reasons) for one security finding record.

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
        reasons.append("complete record, no security team rule triggered")
    return severity, reasons


def metric_health(record):
    """Per-metric verdicts using security team thresholds (ok/watch/breach/unknown)."""
    verdicts = {}
    for metric in SPEC["metrics"]:
        value = as_number(record.get(metric)) if isinstance(record, dict) else None
        verdicts[metric] = {"value": value, "verdict": verdict_for(metric, value)}
    return verdicts
