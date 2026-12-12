import csv
import unittest
from tempfile import TemporaryDirectory
from metrics.experiment_runner import ExperimentRunner
from metrics.csv_exporter import export_csv

class SimulationTests(unittest.TestCase):
    def test_reproducible(self):
        self.assertEqual(ExperimentRunner().run_standard(),ExperimentRunner().run_standard())
    def test_bounds(self):
        rows=ExperimentRunner().run_standard(12)
        self.assertEqual(len(rows),36)
        for row in rows:
            self.assertGreaterEqual(row["loss_pct"],0)
            self.assertLessEqual(row["loss_pct"],100)
            self.assertLessEqual(row["throughput_mbps"],row["allocated_mbps"]+0.0001)
            self.assertGreaterEqual(row["latency_ms"],0)
    def test_isolation_in_model(self):
        r=ExperimentRunner(); a=r.run_standard(); b=r.run_standard(embb_multiplier=10)
        self.assertEqual([x for x in a if x["slice"]!="eMBB"],[x for x in b if x["slice"]!="eMBB"])
        self.assertGreater(sum(x["loss_pct"] for x in b if x["slice"]=="eMBB"),0)
    def test_bad_config(self):
        with self.assertRaises(ValueError): ExperimentRunner(0)
        with self.assertRaises(ValueError): ExperimentRunner(congestion_pct=101)
    def test_csv(self):
        with TemporaryDirectory() as folder:
            path=export_csv(ExperimentRunner().run_standard(2),folder)
            with open(path,newline="",encoding="utf-8") as f: self.assertEqual(len(list(csv.DictReader(f))),6)

if __name__=="__main__": unittest.main()
