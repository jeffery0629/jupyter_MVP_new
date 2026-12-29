import json
import os
import subprocess
import sys
import tempfile
import unittest


ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.join(ROOT, "audit.py")


def message(blocks):
    return {"type": "message", "message": {"role": "assistant", "blocks": blocks}}


def request(request_id):
    return {"type": "tool_use", "id": request_id, "name": "test_tool", "input": {}}


def result(request_id, is_error):
    return {
        "type": "tool_result",
        "tool_use_id": request_id,
        "is_error": is_error,
        "output": "test",
    }


class AuditCLITests(unittest.TestCase):
    def run_case(self, records):
        with tempfile.TemporaryDirectory() as directory:
            case_path = os.path.join(directory, "case.jsonl")
            with open(case_path, "w", encoding="utf-8", newline="\n") as handle:
                for record in records:
                    handle.write(json.dumps(record, ensure_ascii=False))
                    handle.write("\n")

            completed = subprocess.run(
                [sys.executable, AUDIT, case_path],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
            )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        output = json.loads(completed.stdout)
        self.assertIsInstance(output, dict)
        self.assertEqual(set(output), {"missing", "errors"})
        self.assertIsInstance(output["missing"], list)
        self.assertIsInstance(output["errors"], list)
        return output

    def test_normal_case(self):
        records = [
            message([request("r1"), request("r2"), request("r3")]),
            message([result("r1", False)]),
            message([result("r2", True)]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": ["r3"], "errors": ["r2"]},
        )

    def test_missing_requests(self):
        records = [message([request("m2"), request("m1")])]
        self.assertEqual(
            self.run_case(records),
            {"missing": ["m1", "m2"], "errors": []},
        )

    def test_existing_error_reports(self):
        records = [
            message([request("e1"), request("e2")]),
            message([result("e1", False), result("e2", True)]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": [], "errors": ["e2"]},
        )

    def test_reversed_mixed_reports(self):
        records = [
            message([request("r1"), request("r2"), request("r3")]),
            message([result("r3", False)]),
            message([result("r1", True)]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": ["r2"], "errors": ["r1"]},
        )

    def test_ignores_unrelated_records_and_blocks(self):
        records = [
            {"type": "metadata", "value": "ignored"},
            {
                "type": "message",
                "message": {
                    "role": "assistant",
                    "blocks": [
                        {"type": "text", "text": "ordinary text"},
                        {"type": "thinking", "thinking": "ignored"},
                        request("kept"),
                    ],
                },
            },
            {
                "type": "message",
                "message": {
                    "role": "tool",
                    "blocks": [
                        {"type": "text", "text": "ignored"},
                        result("kept", False),
                    ],
                },
            },
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": [], "errors": []},
        )

    def test_missing_list_sorted_separately(self):
        records = [
            message([request("z"), request("a"), request("m")]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": ["a", "m", "z"], "errors": []},
        )

    def test_error_list_sorted_separately(self):
        records = [
            message([request("z"), request("a"), request("m")]),
            message([result("z", True), result("a", True), result("m", True)]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": [], "errors": ["a", "m", "z"]},
        )

    def test_empty_lists(self):
        records = [
            message([request("ok")]),
            message([result("ok", False)]),
        ]
        self.assertEqual(
            self.run_case(records),
            {"missing": [], "errors": []},
        )


if __name__ == "__main__":
    unittest.main()
