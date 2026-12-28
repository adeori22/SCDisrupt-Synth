import unittest,sys
from pathlib import Path
from dataclasses import replace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import disruption_audit as d
import governance_audit as g
class TestMethodology(unittest.TestCase):
    def test_template_normalization(self):
        self.assertEqual(d.template("Signal  text. Sector context: food; region: NA"),"signal text.")
    def test_connected_components_transitive(self):
        w=[{"id":"1","text":{"a":"shared","b":"x"}},{"id":"2","text":{"a":"shared","b":"y"}},{"id":"3","text":{"a":"z","b":"y"}},{"id":"4","text":{"a":"other"}}]
        self.assertEqual(sorted(map(len,d.components(w))),[1,3])
    def test_data_hash(self):
        import tempfile
        with tempfile.NamedTemporaryFile() as f:
            with self.assertRaises(ValueError):d.load(Path(f.name))
    def test_metrics_perfect_binary(self):
        m=d.metrics([{"y":0},{"y":1}],d.np.array([.01,.99]))
        self.assertEqual(m["balanced_accuracy"],1)
        self.assertEqual(m["average_precision"],1)
    def test_exact_budget(self):
        data=list(g.cases(3,1.0,100))
        for policy in ("random_audit","risk_priority_audit"):
            self.assertEqual(len(g.audited_indices(data,.3,policy)),30)
    def test_priority_ignores_truth_and_hidden_groups(self):
        data=list(g.cases(3,1.0,100))
        counter=[(replace(c,truth=not c.truth),("Z","Z","Z"),r,1-u) for c,_,r,u in data]
        self.assertEqual(g.audited_indices(data,.3,"risk_priority_audit"),g.audited_indices(counter,.3,"risk_priority_audit"))
    def test_spoof_pairing(self):
        a=list(g.cases(42,0,100));b=list(g.cases(42,1,100))
        self.assertEqual([(c.truth,c.votes,c.human_vote,c.provenance,c.high_risk,h,r,u) for c,h,r,u in a],[(c.truth,c.votes,c.human_vote,c.provenance,c.high_risk,h,r,u) for c,h,r,u in b])
    def test_unresolved_full_budget_defers(self):
        a=list(g.cases(42,1,100))
        r=g.evaluate(a,1,0,"risk_priority_audit")
        self.assertEqual(r["defer"],100);self.assertEqual(r["unresolved_checks"],100)
        self.assertEqual(r["false_approval"],0);self.assertEqual(r["false_denial"],0)
    def test_no_audit_same_evidence_aware(self):
        data=list(g.cases(42,1,100))
        self.assertEqual(g.evaluate(data,0,.9,"random_audit"),g.evaluate(data,0,.9,"evidence_aware"))
    def test_same_seed_reproducible(self):
        self.assertEqual(list(g.cases(123,.5,20)),list(g.cases(123,.5,20)))
if __name__=="__main__":unittest.main()
