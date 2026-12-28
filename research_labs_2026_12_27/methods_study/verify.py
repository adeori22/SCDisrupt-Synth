"""Compare deterministic structured results; allow tiny float differences between platforms."""
import argparse,csv,json,math
from pathlib import Path
NAMES=("disruption_structure.json","disruption_splits.csv","disruption_metrics.csv","governance_audit_seed.csv","governance_audit_summary.csv","governance_design.json")
def read_csv(p):
    with p.open(newline="") as f:return list(csv.reader(f))
def same(a,b):
    if a==b:return True
    try:return math.isclose(float(a),float(b),rel_tol=1e-7,abs_tol=1e-9)
    except ValueError:return False
def main():
    p=argparse.ArgumentParser();p.add_argument("reference",type=Path);p.add_argument("reproduced",type=Path);a=p.parse_args()
    for name in NAMES:
        x=a.reference/name;y=a.reproduced/name
        if name.endswith(".json"):assert json.loads(x.read_text())==json.loads(y.read_text()),name
        else:
            c=read_csv(x);d=read_csv(y)
            assert len(c)==len(d) and all(len(u)==len(v) and all(same(s,t) for s,t in zip(u,v)) for u,v in zip(c,d)),name
        print(name+": PASS")
if __name__=="__main__":main()
