import json,tempfile,unittest
from pathlib import Path
import numpy as np
import pandas as pd
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from impactlab.mobility import ingest,features,analyze,block_interval
from impactlab.adaptive import rolling_predictions
from impactlab.witness import chain,checkpoint,Witness,quorum,experiment
from impactlab.bundle import make_demo,verify_bundle
ROOT=Path(__file__).resolve().parents[1]
class TestImpact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.data=ingest(ROOT/"data"/"uci-bike-day.csv")
    def test_observed_integrity(self):
        self.assertEqual(len(self.data),731);self.assertEqual(str(self.data.dteday.min().date()),"2011-01-01")
        self.assertTrue((self.data.cnt==self.data.casual+self.data.registered).all())
    def test_checksum_refusal(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"x";p.write_text("dteday,cnt\n2012-01-01,5\n")
            with self.assertRaises(ValueError):ingest(p)
    def test_no_future_features(self):
        x=self.data.copy();index=512
        a=features(x);x.loc[index:,"cnt"]+=1000;x.loc[index:,"temp"]+=10;b=features(x)
        dt=x.loc[index,"dteday"]
        cols=[c for c in a.columns if c not in ["date","y"]]
        pd.testing.assert_frame_equal(a[a.date<=dt][cols],b[b.date<=dt][cols])
    def test_no_leakage_columns(self):
        c=set(features(self.data).columns)
        self.assertFalse(c&{"casual","registered","temp","hum","windspeed","weathersit","cnt"})
    def test_observed_analysis(self):
        r,b,c,m=analyze(self.data)
        self.assertEqual(m,{"train_rows":337,"calibration_rows":182,"test_rows":184,"raw_rows":731})
        self.assertEqual(len(r),5);self.assertEqual(len(c),15);self.assertTrue(r.n.eq(184).all())
        self.assertTrue(r.coverage.between(0,1).all());self.assertTrue(c.shortfall_rate.between(0,1).all())
    def test_bootstrap_constant(self):self.assertEqual(block_interval(np.ones(40)),(1.,1.))
    def test_adaptive_past_only(self):
        # Use a short prefix through early calendar calibration to limit runtime.
        x=self.data.iloc[:390].copy();y=x.copy();y.loc[380:,"cnt"]+=1000
        a=rolling_predictions(x);b=rolling_predictions(y)
        dt=x.loc[380,"dteday"]
        np.testing.assert_allclose(a[a.date<=dt].prediction,b[b.date<=dt].prediction)
    def test_witness_cases(self):
        r=experiment();self.assertEqual(len(r),10);self.assertTrue(all(x["verified"]==x["expected"] for x in r))
    def test_roster_alias_rejected(self):
        p=Ed25519PrivateKey.generate();k=Ed25519PrivateKey.generate();c=chain([{"x":1}]);a=checkpoint(c,p,"L")
        w=Witness("A",k,"L",p.public_key());r=w.observe(c,a)
        self.assertFalse(quorum(c,a,[r],p.public_key(),{"A":k.public_key(),"B":k.public_key()},"L",1))
    def test_witness_rollback(self):
        p=Ed25519PrivateKey.generate();w=Witness("A",Ed25519PrivateKey.generate(),"L",p.public_key())
        c=chain([{"x":1},{"x":2}]);w.observe(c,checkpoint(c,p,"L"));q=chain([{"x":1}])
        with self.assertRaises(ValueError):w.observe(q,checkpoint(q,p,"L"))
    def test_bundle_verifier(self):
        with tempfile.TemporaryDirectory() as t:
            make_demo(t);p=Path(t);b=json.loads((p/"demo_bundle.json").read_text());a=json.loads((p/"demo_trust.json").read_text())
            self.assertTrue(verify_bundle(b,a));b["chain"][0]["event"]["case"]=99;self.assertFalse(verify_bundle(b,a))
    def test_committed_demo(self):
        b=json.loads((ROOT/"examples/demo_bundle.json").read_text());a=json.loads((ROOT/"examples/demo_trust.json").read_text());self.assertTrue(verify_bundle(b,a))
if __name__=="__main__":unittest.main()
