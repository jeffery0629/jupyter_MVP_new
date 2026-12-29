import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


AUDIT_SCRIPT = Path(__file__).with_name("audit.py")


def run_audit(records):
    with tempfile.TemporaryDirectory() as directory:
        case_path = Path(directory) / "case.jsonl"
        with case_path.open("w", encoding="utf-8") as output:
            for record in records:
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
        completed = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), str(case_path)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    if completed.returncode != 0:
        raise AssertionError(
            "audit.py exited with {}: {}".format(
                completed.returncode, completed.stderr
            )
        )
    return json.loads(completed.stdout)


def message(blocks):
    return {"type": "message", "message": {"role": "assistant", "blocks": blocks}}


class AuditCliTests(unittest.TestCase):
    def test_normal_no_missing_or_errors(self):
        records = [
            message([
                {"type": "tool_use", "id": "r1", "name": "read"},
                {"type": "tool_use", "id": "r2", "name": "read"},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "r2", "is_error": False},
                {"type": "tool_result", "tool_use_id": "r1", "is_error": False},
            ]),
        ]
        self.assertEqual(run_audit(records), {"missing": [], "errors": []})

    def test_missing_requests_recorded_separately(self):
        records = [
            message([
                {"type": "tool_use", "id": "r3", "name": "read"},
                {"type": "tool_use", "id": "r1", "name": "read"},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "r1", "is_error": False},
            ]),
        ]
        self.assertEqual(run_audit(records), {"missing": ["r3"], "errors": []})

    def test_error_requests_recorded_separately(self):
        records = [
            message([{"type": "tool_use", "id": "r2", "name": "read"}]),
            message([
                {"type": "tool_result", "tool_use_id": "r2", "is_error": True},
            ]),
        ]
        self.assertEqual(run_audit(records), {"missing": [], "errors": ["r2"]})

    def test_reverse_mixed_results(self):
        records = [
            message([
                {"type": "tool_use", "id": "r1", "name": "read"},
                {"type": "tool_use", "id": "r2", "name": "read"},
                {"type": "tool_use", "id": "r3", "name": "read"},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "r3", "is_error": False},
                {"type": "tool_result", "tool_use_id": "r1", "is_error": False},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "r2", "is_error": True},
            ]),
        ]
        self.assertEqual(run_audit(records), {"missing": [], "errors": ["r2"]})

    def test_ignores_unrelated_records_and_blocks(self):
        records = [
            {"type": "event", "message": {"blocks": [
                {"type": "tool_use", "id": "ignored-event", "name": "read"}
            ]}},
            message([
                {"type": "text", "text": "ordinary text"},
                {"type": "thinking", "text": "thought"},
                {"type": "tool_use", "id": "r1", "name": "read"},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "r1", "is_error": False},
            ]),
        ]
        self.assertEqual(run_audit(records), {"missing": [], "errors": []})

    def test_both_groups_sorted(self):
        records = [
            message([
                {"type": "tool_use", "id": "z", "name": "read"},
                {"type": "tool_use", "id": "b", "name": "read"},
                {"type": "tool_use", "id": "a", "name": "read"},
                {"type": "tool_use", "id": "m", "name": "read"},
            ]),
            message([
                {"type": "tool_result", "tool_use_id": "m", "is_error": True},
                {"type": "tool_result", "tool_use_id": "a", "is_error": True},
                {"type": "tool_result", "tool_use_id": "z", "is_error": False},
            ]),
        ]
        self.assertEqual(
            run_audit(records),
            {"missing": ["b"], "errors": ["a", "m"]},
        )


if __name__ == "__main__":
    unittest.main()
