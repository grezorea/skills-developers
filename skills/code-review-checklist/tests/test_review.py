import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import review

SECRET = "sk-live-1234567890abcdef"

class ReviewTests(unittest.TestCase):
    def test_secret_flagged_and_value_never_printed(self):
        findings = review.scan_text("app.py", f'api_key = "{SECRET}"\n')
        self.assertEqual(findings[0]["severity"], "critical")
        blob = review.to_markdown(findings) + json.dumps(findings)
        self.assertNotIn(SECRET, blob)
        self.assertIn("redacted", blob)

    def test_placeholder_secret_ignored(self):
        self.assertEqual(review.scan_text("a.py", 'api_key = "your-api-key-here"\n'), [])

    def test_debug_todo_bare_except_eval(self):
        text = "print('x')\n# TODO fix\ntry:\n    pass\nexcept:\n    eval(data)\n"
        rules = {f["rule"] for f in review.scan_text("a.py", text)}
        self.assertTrue({"debug-output", "todo", "bare-except", "eval-exec"} <= rules)

    def test_clean_code_no_findings(self):
        self.assertEqual(review.scan_text("a.py", "def add(a, b):\n    return a + b\n"), [])

    def test_diff_only_added_lines(self):
        diff = ("--- a/app.py\n+++ b/app.py\n@@ -1,2 +1,3 @@\n"
                " import os\n-print('old debug')\n+print('new debug')\n")
        findings = review.scan_diff(diff)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["file"], "app.py")
        self.assertEqual(findings[0]["line"], 2)

    def test_long_line_info(self):
        findings = review.scan_text("a.py", "x = " + "1 + " * 40 + "1\n")
        self.assertIn("long-line", {f["rule"] for f in findings})

    def test_cli_fail_on_critical(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "app.py"; src.write_text(f'token = "{SECRET}"\n')
            script = Path(__file__).resolve().parents[1] / "scripts" / "review.py"
            proc = subprocess.run([sys.executable, str(script), str(src), "--fail-on", "critical"],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn(SECRET, proc.stdout)

if __name__ == "__main__":
    unittest.main()
