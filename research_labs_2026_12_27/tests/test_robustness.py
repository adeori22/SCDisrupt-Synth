import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'robustness'))
import run as r
class RobustnessTests(unittest.TestCase):
    def test_adaptive_determinism(self):
        h=r.s.synthetic('seasonal',1001,120)
        self.assertEqual(r.adaptive(h,12,4),r.adaptive(h,12,4))
    def test_no_future_input(self):
        h=r.s.synthetic('level_shift',1000)
        altered=h[:108]+[999999]*36
        self.assertEqual(r.adaptive(h[:108],12,4),r.adaptive(altered[:108],12,4))
    def test_governance_repeatability(self):
        self.assertEqual(list(r.governance_cases(99,.5,.5,.25,20)),list(r.governance_cases(99,.5,.5,.25,20)))
    def test_spoof_observed_group(self):
        self.assertTrue(all(c.groups==('A','B','C') for c in r.governance_cases(99,1,1,0,20)))
    def test_no_spoof_group(self):
        self.assertTrue(all(c.groups==('A','A','C') for c in r.governance_cases(99,1,0,0,20)))
    def test_governance_counts(self):
        cases=list(r.governance_cases(99,.9,.5,.45,400))
        for p in r.g.POLICIES:
            d=r.g.evaluate(cases,p)
            self.assertEqual(sum(d[k] for k in ('true_positive','true_negative','false_approval','false_denial','defer_positive','defer_negative')),400)
    def test_summary(self):
        self.assertEqual(r.summary([{'k':1,'v':2},{'k':1,'v':4}],('k',),('v',)),[{'k':1,'seeds':2,'v':3}])
if __name__=='__main__':unittest.main()
