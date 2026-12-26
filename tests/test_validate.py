import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import validate  # noqa: E402

GOOD = {"when": "2026-12-19T09:12:04Z", "what": "drafted post", "input": "goal", "output": "draft.md", "approval": "none", "result": "succeeded"}


class Receipts(unittest.TestCase):
    def test_valid_draft_with_no_approval_passes(self):
        self.assertEqual(validate.check(GOOD, gate=("publish", "send")), [])

    def test_publish_without_approval_fails_when_gated(self):
        r = dict(GOOD, what="publish newsletter issue")
        self.assertTrue(validate.check(r, gate=("publish",)))

    def test_publish_without_approval_passes_when_not_gated(self):
        r = dict(GOOD, what="publish newsletter issue")
        self.assertEqual(validate.check(r), [])

    def test_publish_with_approval_passes(self):
        r = dict(GOOD, what="publish newsletter issue", approval="owner yes 2026-12-19T09:39:51Z")
        self.assertEqual(validate.check(r, gate=("publish",)), [])

    def test_blank_field_and_bad_time_and_bad_result_fail(self):
        self.assertTrue(validate.check(dict(GOOD, approval=" ")))
        self.assertTrue(validate.check(dict(GOOD, when="yesterday")))
        self.assertTrue(validate.check(dict(GOOD, result="done")))

    def test_unknown_is_a_valid_result(self):
        self.assertEqual(validate.check(dict(GOOD, result="unknown")), [])

    def test_invalid_jsonl_line_reports_line_number_and_exits_2(self):
        import json
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8") as handle:
            handle.write(json.dumps(GOOD) + "\n")
            handle.write("\n")
            handle.write("{not json\n")
            path = handle.name
        try:
            proc = subprocess.run([sys.executable, os.path.join(ROOT, "validate.py"), path], capture_output=True, text=True)
        finally:
            os.unlink(path)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("line 3", proc.stderr)

    def test_cli_exit_codes(self):
        good = os.path.join(ROOT, "examples", "good.jsonl")
        bad = os.path.join(ROOT, "examples", "bad.jsonl")
        run = lambda *a: subprocess.run([sys.executable, os.path.join(ROOT, "validate.py"), *a], capture_output=True, text=True).returncode
        self.assertEqual(run(good, "--gate", "publish,send"), 0)
        self.assertEqual(run(bad, "--gate", "publish,send"), 1)
        self.assertEqual(run(os.path.join(ROOT, "nope.jsonl")), 2)


if __name__ == "__main__":
    unittest.main()
