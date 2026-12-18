import unittest, json
from pathlib import Path

r = json.loads(Path("report.json").read_text())


class Report(unittest.TestCase):
    def test_grain(self):
        keys = ["dept", "day"]
        self.assertEqual(len(r), len({tuple(x[k] for k in keys) for x in r}))

    def test_reconciliation(self):
        self.assertTrue(
            len(r) == 392
            and all(
                abs(abs(x["actual"] - x["forecast"]) - x["error"]) < 0.001 for x in r
            )
        )

    def test_complete(self):
        self.assertTrue(all(v is not None for row in r for v in row.values()))
