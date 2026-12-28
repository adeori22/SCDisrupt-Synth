import unittest
import numpy as np
import decision as d
import governance as g
class DecisionTests(unittest.TestCase):
    def test_loss(self):
        self.assertEqual(d.loss(5,7,3),6);self.assertEqual(d.loss(7,5,3),2)
    def test_prefix(self):
        series=np.arange(200,dtype=float)+50+np.sin(np.arange(200))
        a=d.decisions(series);series[171:]*=2
        b=d.decisions(series);assert len(a)==len(b)
        self.assertEqual([x for x in a if x["target"]<=170],[x for x in b if x["target"]<=170])
    def test_equivalent_control(self):
        rows=d.decisions(np.arange(150,dtype=float)+100)
        a=[x["q"] for x in rows if x["policy"]=="forecast_quantile36"]
        b=[x["q"] for x in rows if x["policy"]=="historical_growth36"]
        np.testing.assert_allclose(a,b,rtol=1e-14)
    def test_quantile_monotonic(self):
        rows=d.decisions(np.arange(145,dtype=float)+100)
        for t in set(x["target"] for x in rows):
            for m in d.METHODS:
                qs=[x["q"] for x in rows if x["target"]==t and x["policy"]==m]
                self.assertTrue(qs[0]<=qs[1]<=qs[2]+1e-12)
class GovernanceTests(unittest.TestCase):
    def test_strict_safety(self):
        r=g.explore("strict",7);self.assertEqual(r["violating_commit_traces"],0);self.assertGreater(r["commit_traces"],0)
    def test_mutations(self):
        for m in g.MUTANTS:
            with self.subTest(m=m):self.assertGreater(g.explore(m,7)["violating_commit_traces"],0)
    def test_oracle(self):
        self.assertEqual(g.trace_violation(("request","approve_independent","challenge","commit")),["unresolved_challenge"])
        self.assertEqual(g.trace_violation(("request","approve_independent","challenge","resolve_independent","commit")),[])
    def test_revoked(self):
        s=g.State(requested=True,approval=0,revoked=True)
        self.assertIsNone(g.step(s,"commit"))
if __name__=="__main__":unittest.main()
