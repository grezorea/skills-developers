#!/usr/bin/env python3
"""Code review checklist scanner. Stdlib only, offline, read-only.

Findings never include a secret value: secret-like lines are reported by
file/line/rule with the value redacted. Diff mode inspects added lines
only. This is a checklist aid, not a security audit.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

SECRET_RE = re.compile(
    r"(?i)\b(api[_-]?key|secret|password|passwd|token|private[_-]?key)\b\s*[:=]\s*['\"]([^'\"]{8,})['\"]")
PLACEHOLDERS = ("your-", "your_", "example", "placeholder", "changeme", "xxxx", "<", "${", "os.environ", "getenv")
DEBUG_RE = re.compile(r"^\s*(print\(|console\.log\(|debugger\b|pdb\.set_trace|breakpoint\(\))")
TODO_RE = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b")
TEXT_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".go", ".rb", ".php",
            ".c", ".h", ".cpp", ".cs", ".sh", ".yml", ".yaml", ".toml", ".json",
            ".md", ".txt", ".html", ".css", ".sql"}
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}


def scan_line(name: str, lineno: int, line: str) -> list[dict]:
    out = []
    def add(sev, rule, msg):
        out.append({"file": name, "line": lineno, "severity": sev, "rule": rule, "message": msg})
    m = SECRET_RE.search(line)
    if m and not any(p in m.group(2).lower() for p in PLACEHOLDERS):
        add("critical", "secret-like-assignment",
            f"Possible hard-coded {m.group(1)} (value redacted). If real, rotate it; do not paste it anywhere.")
    if DEBUG_RE.search(line):
        add("warning", "debug-output", "Debug output left in code; remove or use proper logging.")
    if re.search(r"^\s*except\s*:", line):
        add("warning", "bare-except", "Bare except swallows all errors; catch a specific exception.")
    if re.search(r"\b(eval|exec)\s*\(", line):
        add("warning", "eval-exec", "eval/exec on data is a code-injection risk; find a safer alternative.")
    t = TODO_RE.search(line)
    if t:
        add("info", "todo", f"{t.group(1)} left in code; link a ticket or resolve it.")
    if len(line.rstrip("\n")) > 120:
        add("info", "long-line", f"Line is {len(line.rstrip())} chars (>120); consider wrapping for readability.")
    return out


def scan_text(name: str, text: str) -> list[dict]:
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        findings += scan_line(name, i, line)
    return findings


def scan_diff(text: str) -> list[dict]:
    findings, current, lineno = [], "(diff)", 0
    for raw in text.splitlines():
        if raw.startswith("+++ "):
            current = raw[4:].strip().removeprefix("b/")
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            lineno = int(m.group(1)) - 1 if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            lineno += 1
            findings += scan_line(current, lineno, raw[1:])
        elif not raw.startswith("-"):
            lineno += 1
    return findings


def scan_path(path: Path) -> list[dict]:
    findings = []
    files = [path] if path.is_file() else sorted(
        p for p in path.rglob("*") if p.is_file()
        and p.suffix.lower() in TEXT_EXT
        and not any(part in SKIP_DIRS for part in p.parts))
    for p in files:
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue
        findings += scan_text(str(p), text)
    return findings


def summarise(findings: list[dict]) -> dict:
    counts = {"critical": 0, "warning": 0, "info": 0}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    return {"total": len(findings), **counts}


def to_markdown(findings: list[dict]) -> str:
    s = summarise(findings)
    lines = ["# Code review checklist", "",
             f"Findings: {s['total']} (critical {s['critical']}, warning {s['warning']}, info {s['info']})",
             "", "Secret values are redacted by design. A clean scan is not an approval —",
             "still review intent, edge cases, tests and error handling by hand.", ""]
    if not findings:
        lines.append("No mechanical findings. Proceed to the human checklist in references/checklist.md.")
    for sev in ("critical", "warning", "info"):
        group = [f for f in findings if f["severity"] == sev]
        if group:
            lines += [f"## {sev.capitalize()}", ""]
            lines += [f"- [ ] `{f['file']}:{f['line']}` **{f['rule']}** — {f['message']}" for f in group]
            lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Scan a diff or folder for review-checklist issues (read-only).")
    ap.add_argument("path", nargs="?", help="Source file or folder to scan")
    ap.add_argument("--diff", help="Unified diff/patch file (added lines only)")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    ap.add_argument("--fail-on", choices=["critical", "warning", "info"],
                    help="Exit 1 if a finding at or above this severity exists")
    args = ap.parse_args(argv)
    if bool(args.path) == bool(args.diff):
        ap.error("give exactly one of: a path, or --diff FILE")
    if args.diff:
        findings = scan_diff(Path(args.diff).read_text(encoding="utf-8", errors="replace"))
    else:
        findings = scan_path(Path(args.path))
    md = to_markdown(findings)
    if args.out_md: Path(args.out_md).write_text(md + "\n", encoding="utf-8")
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(
            {"summary": summarise(findings), "findings": findings}, indent=2) + "\n", encoding="utf-8")
    if not args.out_md and not args.out_json:
        print(md)
    else:
        s = summarise(findings)
        print(f"{s['total']} findings (critical {s['critical']}, warning {s['warning']}, info {s['info']})")
    if args.fail_on:
        order = {"info": 0, "warning": 1, "critical": 2}
        if any(order[f["severity"]] >= order[args.fail_on] for f in findings):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
