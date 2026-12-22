#!/usr/bin/env python3
"""API contract checker: payload validation + spec diff. Stdlib only.

Offline, read-only. Breaking = removed endpoint/field, type change, or a
field becoming required. Only reports what the input files declare.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

TYPES = {"string": str, "boolean": bool, "array": list, "object": dict}


def type_ok(expected: str, value) -> bool:
    if expected == "null": return value is None
    if expected == "integer": return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number": return isinstance(value, (int, float)) and not isinstance(value, bool)
    cls = TYPES.get(expected)
    return isinstance(value, cls) if cls else True  # unknown type: do not guess


def validate(schema: dict, payload, path: str = "$") -> tuple[list[str], list[str]]:
    """Return (errors, warnings) with JSON paths."""
    errors, warnings = [], []
    expected = schema.get("type")
    if expected and not type_ok(expected, payload):
        errors.append(f"{path}: expected {expected}, got {type(payload).__name__}")
        return errors, warnings
    if "enum" in schema and payload not in schema["enum"]:
        errors.append(f"{path}: {payload!r} is not one of {schema['enum']}")
    if isinstance(payload, dict):
        props = schema.get("properties", {})
        for field in schema.get("required", []):
            if field not in payload:
                errors.append(f"{path}.{field}: required field missing")
        for key, value in payload.items():
            if key in props:
                e, w = validate(props[key], value, f"{path}.{key}")
                errors += e; warnings += w
            elif props:
                warnings.append(f"{path}.{key}: not declared in schema (extra field)")
    if isinstance(payload, list) and "items" in schema:
        for i, item in enumerate(payload):
            e, w = validate(schema["items"], item, f"{path}[{i}]")
            errors += e; warnings += w
    return errors, warnings


def normalise_spec(spec: dict) -> tuple[set, dict]:
    endpoints = set()
    if "paths" in spec:  # OpenAPI-style
        for path, methods in (spec.get("paths") or {}).items():
            for method in (methods or {}):
                if method.lower() in ("get", "post", "put", "patch", "delete", "head", "options"):
                    endpoints.add((method.upper(), path))
        schemas = ((spec.get("components") or {}).get("schemas") or {})
    else:  # simple format
        for ep in spec.get("endpoints", []):
            endpoints.add((str(ep.get("method", "GET")).upper(), ep.get("path", "")))
        schemas = spec.get("schemas", {})
    return endpoints, schemas


def diff_specs(old: dict, new: dict) -> list[dict]:
    changes = []
    def add(kind, breaking, detail):
        changes.append({"kind": kind, "breaking": breaking, "detail": detail})
    old_eps, old_schemas = normalise_spec(old)
    new_eps, new_schemas = normalise_spec(new)
    for method, path in sorted(old_eps - new_eps):
        add("endpoint-removed", True, f"{method} {path} removed")
    for method, path in sorted(new_eps - old_eps):
        add("endpoint-added", False, f"{method} {path} added")
    for name in sorted(set(old_schemas) - set(new_schemas)):
        add("schema-removed", True, f"schema {name} removed")
    for name in sorted(set(new_schemas) - set(old_schemas)):
        add("schema-added", False, f"schema {name} added")
    for name in sorted(set(old_schemas) & set(new_schemas)):
        o, n = old_schemas[name], new_schemas[name]
        o_props, n_props = o.get("properties", {}), n.get("properties", {})
        o_req, n_req = set(o.get("required", [])), set(n.get("required", []))
        for field in sorted(set(o_props) - set(n_props)):
            add("field-removed", True, f"{name}.{field} removed")
        for field in sorted(set(n_props) - set(o_props)):
            add("field-added", field in n_req,
                f"{name}.{field} added" + (" as required" if field in n_req else " (optional)"))
        for field in sorted(set(o_props) & set(n_props)):
            ot, nt = o_props[field].get("type"), n_props[field].get("type")
            if ot and nt and ot != nt:
                add("field-type-changed", True, f"{name}.{field} type {ot} -> {nt}")
            if field in n_req and field not in o_req:
                add("field-became-required", True, f"{name}.{field} became required")
            if field in o_req and field not in n_req:
                add("field-became-optional", False, f"{name}.{field} became optional")
    return changes


def to_markdown(changes: list[dict]) -> str:
    breaking = [c for c in changes if c["breaking"]]
    lines = ["# API contract diff", "",
             f"{len(changes)} change(s), {len(breaking)} breaking.", ""]
    if breaking:
        lines += ["## Breaking — consumers must be told before release", ""]
        lines += [f"- **{c['kind']}**: {c['detail']}" for c in breaking] + [""]
    rest = [c for c in changes if not c["breaking"]]
    if rest:
        lines += ["## Non-breaking", ""] + [f"- {c['kind']}: {c['detail']}" for c in rest] + [""]
    if not changes:
        lines.append("No differences found in endpoints or schemas.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate a payload or diff two API specs (offline).")
    ap.add_argument("--old"); ap.add_argument("--new")
    ap.add_argument("--schema"); ap.add_argument("--payload")
    ap.add_argument("--out-md"); ap.add_argument("--out-json")
    args = ap.parse_args(argv)
    if args.old and args.new:
        changes = diff_specs(json.loads(Path(args.old).read_text()),
                             json.loads(Path(args.new).read_text()))
        md = to_markdown(changes)
        if args.out_md: Path(args.out_md).write_text(md + "\n")
        if args.out_json: Path(args.out_json).write_text(json.dumps({"changes": changes}, indent=2) + "\n")
        if not args.out_md and not args.out_json: print(md)
        else: print(f"{len(changes)} changes, {sum(c['breaking'] for c in changes)} breaking")
        return 1 if any(c["breaking"] for c in changes) else 0
    if args.schema and args.payload:
        errors, warnings = validate(json.loads(Path(args.schema).read_text()),
                                    json.loads(Path(args.payload).read_text()))
        for e in errors: print(f"ERROR {e}")
        for w in warnings: print(f"warning {w}")
        print("payload valid" if not errors else f"{len(errors)} error(s)")
        return 1 if errors else 0
    ap.error("give --old + --new, or --schema + --payload")
    return 2


if __name__ == "__main__":
    sys.exit(main())
