import json
import unittest
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from reporter import build_summary

ROOT = Path(__file__).resolve().parents[1]


class ReportTests(unittest.TestCase):
    def render(self, data):
        env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
        return env.get_template("report_template.html").render(
            summary=build_summary(data), hosts=data["hosts"], scan=data["scan_info"])

    def test_example(self):
        data = json.loads((ROOT / "samples/scan_exploits_exemple.json").read_text())
        result = build_summary(data)
        for key, value in dict(hosts=2, services=43, cves=292, distinct=203,
                               exploit_count=99, referenced=64, urgent=4).items():
            self.assertEqual(result[key], value)
        self.assertIn("Confier en premier les 4 occurrences", self.render(data))

    def test_no_observation(self):
        self.assertIn("Vérifier la couverture", self.render({"hosts": [], "scan_info": {}}))

    def test_missing_priority(self):
        data = {"hosts": [{"services": [{"cves": [{"id": "A"}]}]}], "scan_info": {}}
        self.assertEqual(build_summary(data)["unknown"], 1)
        self.assertIn("N/D", self.render(data))

    def test_pdf_output(self):
        try:
            from weasyprint import HTML
        except ModuleNotFoundError as exc:
            if exc.name != "weasyprint":
                raise
            self.skipTest("WeasyPrint absent")
        html = self.render({"hosts": [], "scan_info": {}})
        self.assertTrue(HTML(string=html).write_pdf().startswith(b"%PDF-"))
