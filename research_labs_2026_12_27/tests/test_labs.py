import unittest,sys,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'supplychain/src'),str(ROOT/'governance/src')]
import supplychain_lab as s
import governance_lab as g
class Supply(unittest.TestCase):
    def test_quantile(self):self.assertEqual(s.quantile([3,1,2,4],.75),3)
    def test_cost(self):self.assertEqual(s.cost(4,7),12);self.assertEqual(s.cost(9,7),2)
    def test_constant(self):
        for p in s.POLICIES:self.assertEqual(s.decision([5]*24,p),5)
    def test_leakage(self):
        x=[10+i for i in range(48)]
        for p in s.POLICIES:self.assertEqual(s.decision(x[:30],p),s.decision((x[:30]+[9000]*18)[:30],p))
    def test_bad(self):
        for x in ([],[-1],[float('nan')]):
            with self.assertRaises(ValueError):s.decision(x,'last')
    def test_cost_optimal_empirical(self):
        x=[1,2,2,4,8];q=s.quantile(x,.8)
        self.assertLessEqual(sum(s.cost(q,d) for d in x),min(sum(s.cost(k,d) for d in x) for k in range(10)))
    def test_rolling(self):
        r=s.rolling_test([10]*48,36,12);self.assertTrue(all(x['mean_loss']==0 and x['periods']==12 for x in r))
    def test_rng(self):self.assertEqual(s.synthetic('rare_surge',1),s.synthetic('rare_surge',1))
    def test_interval(self):self.assertEqual(s.paired_bootstrap([3]*30),[3,3])
class Gov(unittest.TestCase):
    def test_exhaustive(self):
        n=0
        for votes in itertools.product((-1,0,1),repeat=3):
            for groups in itertools.product(('A','B','C'),repeat=3):
                for prov,risk,human in itertools.product((False,True),repeat=3):
                    c=g.Case(True,votes,groups,prov,risk,human)
                    action,review=g.decide(c,'evidence_aware')
                    eligible=sum(v==1 for v in votes)>=2 and len({x for x,v in zip(groups,votes) if v==1})>=2 and prov
                    self.assertEqual(action=='approve',eligible and (not risk or human))
                    self.assertEqual(review,eligible and risk)
                    n+=1
        self.assertEqual(n,5832)
    def test_correlated(self):
        c=g.Case(False,(1,1,-1),('A','A','B'),True,False,False)
        self.assertEqual(g.decide(c,'majority')[0],'approve');self.assertEqual(g.decide(c,'evidence_aware')[0],'defer')
    def test_human_error(self):
        c=g.Case(False,(1,1,1),('A','B','C'),True,True,True)
        self.assertEqual(g.decide(c,'evidence_aware'),('approve',True))
    def test_provenance(self):
        c=g.Case(True,(1,1,1),('A','B','C'),False,False,True)
        self.assertEqual(g.decide(c,'evidence_aware')[0],'defer')
    def test_counts(self):
        for p in g.POLICIES:
            r=g.evaluate(g.cases('correlated',1),p)
            self.assertEqual(sum(r[k] for k in ('true_positive','true_negative','false_approval','false_denial','defer_positive','defer_negative')),500)
            self.assertAlmostEqual(r['coverage']+r['defer_rate'],1)
    def test_determinism(self):self.assertEqual(list(g.cases('review_error',4)),list(g.cases('review_error',4)))
if __name__=='__main__':unittest.main()
