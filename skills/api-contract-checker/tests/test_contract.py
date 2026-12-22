import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import contract

SCHEMA = {"type": "object", "required": ["id", "total"],
          "properties": {"id": {"type": "string"}, "total": {"type": "number"},
                         "currency": {"type": "string", "enum": ["USD", "PKR"]},
                         "items": {"type": "array", "items": {
                             "type": "object", "required": ["sku"],
                             "properties": {"sku": {"type": "string"}}}}}}

class ValidateTests(unittest.TestCase):
    def test_valid_payload(self):
        errors, _ = contract.validate(SCHEMA, {"id": "1", "total": 5, "currency": "USD"})
        self.assertEqual(errors, [])

    def test_missing_required_and_type_and_enum(self):
        errors, _ = contract.validate(SCHEMA, {"total": "five", "currency": "EUR"})
        joined = " ".join(errors)
        self.assertIn("$.id", joined); self.assertIn("expected number", joined)
        self.assertIn("EUR", joined)

    def test_nested_path_and_extra_field_warning(self):
        errors, warnings = contract.validate(
            SCHEMA, {"id": "1", "total": 5, "items": [{}], "surprise": True})
        self.assertTrue(any("$.items[0].sku" in e for e in errors))
        self.assertTrue(any("surprise" in w for w in warnings))

    def test_bool_is_not_integer(self):
        errors, _ = contract.validate({"type": "integer"}, True)
        self.assertEqual(len(errors), 1)

class DiffTests(unittest.TestCase):
    OLD = {"endpoints": [{"method": "GET", "path": "/orders"},
                          {"method": "DELETE", "path": "/orders/{id}"}],
           "schemas": {"Order": {"required": ["id"],
                        "properties": {"id": {"type": "string"},
                                       "note": {"type": "string"}}}}}
    NEW = {"endpoints": [{"method": "GET", "path": "/orders"}],
           "schemas": {"Order": {"required": ["id", "currency"],
                        "properties": {"id": {"type": "integer"},
                                       "currency": {"type": "string"}}}}}

    def test_breaking_changes_flagged(self):
        changes = contract.diff_specs(self.OLD, self.NEW)
        breaking = {c["kind"] for c in changes if c["breaking"]}
        self.assertTrue({"endpoint-removed", "field-removed",
                         "field-type-changed", "field-added"} <= breaking)

    def test_additive_change_not_breaking(self):
        new = json.loads(json.dumps(self.OLD))
        new["schemas"]["Order"]["properties"]["gift"] = {"type": "boolean"}
        changes = contract.diff_specs(self.OLD, new)
        self.assertEqual([c for c in changes if c["breaking"]], [])

    def test_openapi_paths_format(self):
        old = {"paths": {"/a": {"get": {}}, "/b": {"post": {}}}}
        new = {"paths": {"/a": {"get": {}}}}
        changes = contract.diff_specs(old, new)
        self.assertEqual(changes[0]["kind"], "endpoint-removed")
        self.assertTrue(changes[0]["breaking"])

    def test_cli_diff_exit_code(self):
        with tempfile.TemporaryDirectory() as d:
            o, n = Path(d) / "o.json", Path(d) / "n.json"
            o.write_text(json.dumps(self.OLD)); n.write_text(json.dumps(self.NEW))
            script = Path(__file__).resolve().parents[1] / "scripts" / "contract.py"
            proc = subprocess.run([sys.executable, str(script), "--old", str(o), "--new", str(n)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Breaking", proc.stdout)

if __name__ == "__main__":
    unittest.main()
