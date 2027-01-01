import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from generate_tracker import build


class BuildTest(unittest.TestCase):
    def test_sample_workbook(self):
        wb = build(True)
        self.assertEqual(wb.sheetnames, ["Daily Entry", "By Client", "By Category"])
        self.assertEqual(wb["Daily Entry"].max_row, 61)

    def test_blank_template(self):
        self.assertTrue(build(False).sheetnames)


if __name__ == "__main__":
    unittest.main()
