import tempfile,unittest
from pathlib import Path
from compare_results import compare
from run_stress import source_stress,inventory_heterogeneity
from researchkit.common import load
class Tests(unittest.TestCase):
    def test_comparator(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a";q=Path(d)/"b"
            p.write_text("model,metric\na,0.25\n")
            q.write_text("model,metric\na,0.25000001\n")
            self.assertTrue(compare(p,q)["matched"])
            q.write_text("model,metric\nb,0.25\n")
            self.assertFalse(compare(p,q)["matched"])
            q.write_text("model,metric\na,0.7\n")
            self.assertFalse(compare(p,q)["matched"])
            q.write_text("model,metric\na,nan\n")
            self.assertFalse(compare(p,q)["matched"])
    def test_no_missing_file(self):
        with self.assertRaises(FileNotFoundError):compare(Path("/absent"),Path("/absent"))
    def test_source_units(self):
        x=source_stress(load("disruption_template_holdout"))
        self.assertEqual(len(x),9);self.assertEqual(x.n.nunique(),1);self.assertEqual(x.n.iloc[0],90)
        self.assertEqual(x.threshold.nunique(),1);self.assertTrue(x.average_precision.between(0,1).all())
    def test_group_units(self):
        x=inventory_heterogeneity(load("inventory_decision_challenge"))
        self.assertEqual(len(x),20);self.assertEqual(x.n.sum(),480)
        self.assertAlmostEqual((x.mean_reduction*x.n).sum()/x.n.sum(),3.2708333333,places=5)
if __name__=="__main__":unittest.main()
