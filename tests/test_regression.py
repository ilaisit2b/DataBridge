from pathlib import Path
import unittest

from databridge.app import Application


class RegressionTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()
        self.run_job = self.app.runner.run

    def test_shift(self):
        lines = Path("data/shift.csv").read_text().splitlines()
        result = self.run_job("J17", "station-a", lines)
        rows = [(r.external_id, r.value) for r in self.app.store.all()]
        self.assertEqual(rows, [("A", 10), ("C", 30)])
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 40})
        self.assertEqual((result.status, result.imported), ("PARTIAL", 2))
        self.assertEqual(result.errors, ((2, "invalid integer"),))

    def test_all_invalid(self):
        result = self.run_job("J", "a", ["A,-1", " ,1", "B", "C,2,3"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.errors, ((1, "negative value"), (2, "empty id"),
                                         (3, "expected two fields"), (4, "expected two fields")))
        self.assertEqual(self.app.store.all(), [])

    def test_corrected_retry(self):
        self.run_job("J17", "a", ["A,10", "B,20x"])
        retry = self.run_job("J17", "a", ["B,20"])
        self.assertEqual(retry.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("a"), {"count": 2, "total": 30})

    def test_failed_retry(self):
        self.assertEqual(self.run_job("J", "a", ["A,-1"]).status, "FAILED")
        self.assertEqual(self.run_job("J", "a", ["A,0"]).status, "SUCCESS")

    def test_whole_file_retry(self):
        self.run_job("J", "a", ["A,10", "B,20x", "C,30"])
        result = self.run_job("J", "a", ["A,10", "B,20", "C,30"])
        self.assertEqual(self.app.analytics.summary("a"), {"count": 3, "total": 60})
        self.assertEqual((result.status, result.imported), ("SUCCESS", 1))

    def test_conflict(self):
        self.run_job("J1", "a", ["A,10"])
        result = self.run_job("J2", "a", ["A,11"])
        self.assertEqual(result.status, "FAILED")
        self.assertEqual(result.errors, ((1, "value conflict"),))
        self.assertEqual(self.app.analytics.summary("a")["total"], 10)

    def test_same_id_other_source(self):
        self.run_job("J1", "a", [" A ,10"])
        self.run_job("J2", "b", ["A,12"])
        self.run_job("J3", "a", ["A,10"])
        self.assertEqual(self.app.analytics.summary("a")["count"], 1)
        self.assertEqual(self.app.analytics.summary("b")["total"], 12)

    def test_duplicate_count(self):
        result = self.run_job("J", "a", ["A,0", "A,0", "A,1"])
        self.assertEqual((result.status, result.imported, result.duplicates), ("PARTIAL", 1, 1))
        self.assertEqual(result.errors, ((3, "value conflict"),))

    def test_duplicate_only_and_skip(self):
        self.run_job("J1", "a", ["A,10"])
        result = self.run_job("J2", "a", ["A,10"])
        self.assertEqual((result.status, result.imported, result.duplicates), ("SUCCESS", 0, 1))
        skipped = self.run_job("J2", "a", ["A,10"])
        self.assertEqual((skipped.status, skipped.duplicates), ("SKIPPED", 0))

    def test_duplicate_and_error(self):
        self.run_job("J1", "a", ["A,10"])
        result = self.run_job("J2", "a", ["A,10", "B,-1"])
        self.assertEqual((result.status, result.duplicates), ("PARTIAL", 1))
