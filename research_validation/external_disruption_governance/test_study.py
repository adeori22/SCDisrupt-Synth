import unittest
from concurrent_governance import State,step,oracle,explore,MUTANTS
class PolicyTests(unittest.TestCase):
    def execute(self,events,policy='strict'):
        s=State();h=[]
        for e in events:
            r=step(s,e,policy)
            if r is None:return None,h
            s,effect=r
            self.assertFalse(oracle(h,e,effect)) if policy=='strict' else None
            h.append((e,effect))
        return s,h
    def test_atomic_batch(self):
        s,h=self.execute(['request0','request1','approve0','approve1','batch'])
        self.assertEqual(s.used,3);self.assertEqual(h[-1][1],3)
    def test_cross_object(self):
        s,_=self.execute(['request0','request1','approve0','commit1']);self.assertIsNone(s)
    def test_stale(self):
        s,_=self.execute(['request0','approve0','rotate','commit0']);self.assertIsNone(s)
    def test_reapproval(self):
        s,_=self.execute(['request0','approve0','rotate','approve0','commit0']);self.assertEqual(s.used,1)
    def test_revoke(self):
        s,_=self.execute(['request0','approve0','revoke0','commit0']);self.assertIsNone(s)
    def test_replay(self):
        s,_=self.execute(['request0','approve0','commit0','commit0']);self.assertIsNone(s)
    def test_partial_batch(self):
        s,_=self.execute(['request0','approve0','batch']);self.assertIsNone(s)
    def test_mutation_detection(self):
        self.assertEqual(explore('strict',7)['violations'],0)
        for p in MUTANTS:
            with self.subTest(p=p):self.assertGreater(explore(p,7)['violations'],0)
if __name__=='__main__':unittest.main()
