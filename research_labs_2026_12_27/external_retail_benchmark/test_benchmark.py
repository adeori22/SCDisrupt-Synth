import unittest
from pathlib import Path
import numpy as np
import benchmark as b
class Tests(unittest.TestCase):
 def test_dataset(self):
  d,y=b.load(Path(__file__).with_name("rsafs_2026-12-16.csv")); self.assertEqual(len(y),419);self.assertEqual(d[-1],"2026-11-01")
 def test_constant(self):
  for h in b.HORIZONS:
   for p in b.forecast(np.full(150,100.),h).values(): self.assertAlmostEqual(p,100.)
 def test_last(self):
  self.assertEqual(b.forecast(np.arange(1,151,dtype=float),3)["last"],150)
 def test_seasonal(self):
  self.assertEqual(b.forecast(np.arange(1,151,dtype=float),3)["seasonal"],141)
 def test_unreleased_future(self):
  a={"target_i":200,"actual":1.,"pred":{m:1. if m=="ridge" else 10000. for m in b.MODELS[:-1]}}
  self.assertEqual(b.choose([a]*24,199),"last")
 def test_matured_selection(self):
  a={"target_i":200,"actual":1.,"pred":{m:1. if m=="ridge" else 10000. for m in b.MODELS[:-1]}}
  self.assertEqual(b.choose([a]*24,200),"ridge")
 def test_prefix_invariance(self):
  d,y=b.load(Path(__file__).with_name("rsafs_2026-12-16.csv"))
  a=b.run(d[:160],y[:160]); modified=y.copy();modified[160:]*=100
  c=b.run(d[:165],modified[:165])
  lookup={(r["h"],r["origin_i"]):r for r in c}
  for x in a: self.assertEqual(x["pred"],lookup[(x["h"],x["origin_i"])]["pred"])
if __name__=="__main__":unittest.main()
