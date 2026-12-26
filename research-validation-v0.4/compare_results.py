"""Compare numerical CSV outputs, not authorship, independence or impact."""
import argparse,csv,json,hashlib,math
from pathlib import Path
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def compare(left,right,tol=1e-5):
    if tol<0 or not math.isfinite(tol):raise ValueError("invalid tolerance")
    with left.open(newline="") as a,right.open(newline="") as b:
        x=list(csv.reader(a));y=list(csv.reader(b))
    issues=[]
    if not x or not y:issues.append("empty CSV")
    elif x[0]!=y[0]:issues.append("header mismatch")
    if len(x)!=len(y):issues.append("row count mismatch")
    for i,(u,v) in enumerate(zip(x[1:],y[1:]),2):
        if len(u)!=len(v):issues.append(f"row {i}: width mismatch");continue
        for j,(p,q) in enumerate(zip(u,v),1):
            if p==q:continue
            try:
                a,b=float(p),float(q)
                same=math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,abs_tol=tol,rel_tol=tol)
            except ValueError:same=False
            if not same:issues.append(f"row {i}, column {j}: mismatch")
    return {"reference_sha256":digest(left),"candidate_sha256":digest(right),"tolerance":tol,"matched":not issues,"differences":issues}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("reference",type=Path);ap.add_argument("candidate",type=Path);ap.add_argument("--tolerance",type=float,default=1e-5)
    a=ap.parse_args();r=compare(a.reference,a.candidate,a.tolerance);print(json.dumps(r,indent=2));return 0 if r["matched"] else 1
if __name__=="__main__":raise SystemExit(main())
