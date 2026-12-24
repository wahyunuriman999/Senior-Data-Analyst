import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "apex"))
from apex_generate import rows_from_csv
from build_page import inline_json


class CsvTests(unittest.TestCase):
    def read(self, suffix=""):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sales.csv"
            path.write_text("period,dim1,dim2,units,revenue,cost\nJan,A,B,2,10.75,2.50\n" + suffix)
            return rows_from_csv(path)

    def test_money(self):
        row, = self.read()
        self.assertEqual((row["omzet"], row["cogs"]), (10.75, 2.5))

    def test_invalid_rows_abort_whole_report(self):
        for bad in ("Jan,A,B,1.5,2,3", "Jan,A,B,1,NaN,3", "Jan,A", "Jan,,B,2,3,4"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit):
                self.read(bad)

    def test_inline_roundtrip(self):
        label = "</script> Café"
        self.assertNotIn("<", inline_json(label))
        self.assertEqual(json.loads(inline_json(label)), label)


if __name__ == "__main__":
    unittest.main()
