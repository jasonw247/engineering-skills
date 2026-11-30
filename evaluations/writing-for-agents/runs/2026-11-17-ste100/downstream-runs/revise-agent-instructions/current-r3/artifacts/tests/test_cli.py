import io
import json
import unittest

from tool.cli import main


class ReportTest(unittest.TestCase):
    def test_report_prints_count_and_total(self):
        out = io.StringIO()
        self.assertEqual(main(["report"], out), 0)
        self.assertEqual(out.getvalue(), "entries: 3\ntotal: 1725\n")

    def test_report_json_prints_count_and_total(self):
        out = io.StringIO()
        self.assertEqual(main(["report", "--json"], out), 0)
        self.assertEqual(json.loads(out.getvalue()), {"count": 3, "total": 1725})

    def test_help_lists_commands(self):
        out = io.StringIO()
        main(["help"], out)
        self.assertIn("report", out.getvalue())
        self.assertIn("--json", out.getvalue())


if __name__ == "__main__":
    unittest.main()
