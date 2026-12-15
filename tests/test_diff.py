import io
import unittest
from contextlib import redirect_stdout

from diff import compare, print_summary


def report(*ids):
    service = {"port": 443, "protocol": "tcp", "cves": [{"id": i} for i in ids]}
    return {"hosts": [{"ip": "192.0.2.1", "services": [service]}]}


class DiffTests(unittest.TestCase):
    def test_missing_host_does_not_confirm_fix(self):
        result = compare(report("A"), {"hosts": []})
        self.assertEqual(result["summary"]["not_observed_cves"], 1)
        self.assertEqual(result["not_observed_cves"][0]["id"], "A")
        self.assertNotIn("fixed_cves", result)
        self.assertNotIn("fixed_cves", result["summary"])
        output = io.StringIO()
        with redirect_stdout(output):
            print_summary(result)
        self.assertIn("non observées", output.getvalue())
        self.assertNotIn("corrigées", output.getvalue())

    def test_partial_change_on_same_service(self):
        result = compare(report("A", "B"), report("B", "C"))
        self.assertEqual(result["summary"]["unchanged_cves"], 1)
        self.assertEqual([r["id"] for r in result["new_cves"]], ["C"])
        self.assertEqual([r["id"] for r in result["not_observed_cves"]], ["A"])

    def test_identical_reports(self):
        result = compare(report("A"), report("A"))
        self.assertEqual(result["not_observed_cves"], [])
        self.assertEqual(result["summary"]["not_observed_cves"], 0)
