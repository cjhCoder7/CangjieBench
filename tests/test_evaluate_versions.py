"""Check the full-SDK evaluator without requiring a running sandbox."""

import json
import unittest
from io import BytesIO
from unittest.mock import patch

from tools import evaluate_versions


class VersionEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.row = {"id": 7, "solution": "class A {}"}

    def evaluate(self, selected="1.0.1", statuses=(True, True), legacy=False):
        body = {
            "passed": True,
            "run_result": {
                "status": list(statuses),
                "return_code": [0] * len(statuses),
                "failure_kind": ["passed"] * len(statuses),
            },
        }
        stream = BytesIO(json.dumps(body).encode())
        stream.headers = {"X-Cangjie-Version": selected}
        responses = [stream]
        if legacy:
            missing = BytesIO(b'{"failure_kind":"missing_dataset_item"}')
            missing.headers = {}
            responses.insert(0, missing)
        with patch.object(evaluate_versions, "urlopen", side_effect=responses) as send:
            result = evaluate_versions.evaluate(
                "http://localhost", "1.0.1", "ClassEval", self.row, 2, 60
            )
        self.assertEqual(send.call_count, len(responses))
        request = send.call_args_list[0].args[0]
        self.assertEqual(request.full_url, "http://localhost/evaluate_classeval")
        self.assertEqual(json.loads(request.data), dict(self.row, timeout=60, sdk_version="1.0.1"))
        if legacy:
            self.assertEqual(json.loads(send.call_args.args[0].data)["id"], "7")
        return result

    def test_complete_response(self):
        self.assertTrue(self.evaluate()["passed"])

    def test_legacy_sandbox_retry_preserves_integer_id(self):
        result = self.evaluate(legacy=True)
        self.assertTrue(result["passed"])
        self.assertEqual(result["id"], 7)
        self.assertEqual(self.row["id"], 7)

    def test_wrong_version_or_missing_group_cannot_pass(self):
        for result in [self.evaluate("1.0.0"), self.evaluate(statuses=(True,))]:
            self.assertFalse(result["passed"])
            self.assertIn("error", result)

    def test_checks_each_group_independently_of_summary(self):
        result = self.evaluate(statuses=(False, True))
        self.assertFalse(result["passed"])
        self.assertIn("details", result)
