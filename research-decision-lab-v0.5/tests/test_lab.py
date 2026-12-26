import json,os,tempfile,threading,unittest,urllib.request,urllib.error
from pathlib import Path
from types import SimpleNamespace
from http.server import ThreadingHTTPServer
import pandas as pd
import numpy as np
from decisionlab.retail import ingest,forecasts
from decisionlab.audit import experiment,append,checkpoint,verify,rebuild
from decisionlab.inventory import fit,experiment as inv_experiment
from decisionlab.service import inventory_response,forecast_response,handler
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get("RESEARCH_DATA_DIR",ROOT.parent/"research-benchmarks-v0.2"/"data"))
def frame():return pd.read_csv(DATA/"inventory_decision_challenge.csv")
class TestLab(unittest.TestCase):
    def test_forecast_positive(self):
        x=forecasts(np.arange(100,160));self.assertEqual(x["last month"],159);self.assertEqual(x["last year"],148);self.assertTrue(all(np.isfinite(v) and v>0 for v in x.values()))
    def test_forecast_invalid(self):
        with self.assertRaises(ValueError):forecasts([1]*35)
        with self.assertRaises(ValueError):forecast_response({"history":[True]*36})
    def test_ingest_provenance(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"fake.csv";p.write_text("observation_date,MRTSSM44000USS\n2000-01-01,10\n2000-02-01,11\n")
            self.assertEqual(len(ingest(p)),2)
            with self.assertRaises(ValueError):ingest(p,True)
            p.write_text("observation_date,MRTSSM44000USS\n2000-01-01,10\n2000-03-01,11\n")
            with self.assertRaises(ValueError):ingest(p)
    def test_audit_variants(self):
        x=experiment();self.assertEqual(len(x),11);self.assertTrue(all(r["signature_verification"]==r["expected"] for r in x));self.assertFalse(next(r for r in x if r["case"]=="all hashes recomputed")["signature_verification"])
    def test_anchor_tampering(self):
        k=Ed25519PrivateKey.generate();c=rebuild([{"x":1},{"x":2}]);a=checkpoint(c,k,"A")
        self.assertTrue(verify(c,a,k.public_key(),"A"))
        a["signature"]="00"*64;self.assertFalse(verify(c,a,k.public_key(),"A"))
    def test_inventory_holdout(self):
        d=frame()
        with self.assertRaises(ValueError):fit(d)
        r,b=inv_experiment(d);self.assertEqual(len(r),12);self.assertTrue(r.n.eq(480).all());self.assertTrue((r.mean_oracle_regret>=0).all());self.assertTrue(b.groups.eq(20).all())
    def test_inventory_api(self):
        d=frame();m=fit(d[d.split=="train"]);r=json.loads((ROOT/"examples/inventory_request.json").read_text());x=inventory_response(r,m)
        self.assertTrue(0<=x["nominal_order"]<=r["order_capacity"]);self.assertTrue(0<=x["robust_order"]<=r["order_capacity"])
        with self.assertRaises(ValueError):inventory_response(dict(r,realized_period_demand=60),m)
        with self.assertRaises(ValueError):inventory_response(dict(r,order_capacity=-1),m)
    def test_local_http(self):
        d=frame();m=fit(d[d.split=="train"]);r=json.loads((ROOT/"examples/inventory_request.json").read_text())
        with ThreadingHTTPServer(("127.0.0.1",0),handler(m)) as s:
            t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{s.server_port}/",timeout=5) as page:self.assertIn(b"Inventory Decision Lab",page.read())
                q=urllib.request.Request(f"http://127.0.0.1:{s.server_port}/inventory",data=json.dumps(r).encode(),headers={"Content-Type":"application/json"})
                with urllib.request.urlopen(q,timeout=5) as response:self.assertEqual(response.status,200);self.assertIn("robust_order",json.load(response))
            finally:s.shutdown();t.join()
if __name__=="__main__":unittest.main()
