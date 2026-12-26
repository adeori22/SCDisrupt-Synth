import argparse,json,os
from pathlib import Path
import pandas as pd
from decisionlab.retail import ingest,summarize
from decisionlab.inventory import experiment as inventory
from decisionlab.audit import experiment as audit
ROOT=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retail",type=Path,required=True);ap.add_argument("--data-dir",type=Path,default=ROOT.parent/"research-benchmarks-v0.2"/"data");ap.add_argument("--output",type=Path,default=ROOT/"results")
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    r,meta=summarize(ingest(a.retail,True));i,b=inventory(pd.read_csv(a.data_dir/"inventory_decision_challenge.csv"));g=pd.DataFrame(audit())
    for name,x in [("retail_forecast_summary",r),("inventory_robust_summary",i),("inventory_intervals",b),("signed_checkpoint_experiment",g)]:x.to_csv(a.output/(name+".csv"),index=False,float_format="%.6f")
    (a.output/"retail_metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
    print("Observed retail sales",meta)
    print(r[r.period=="all test"].to_string(index=False));print(i.to_string(index=False));print(b.to_string(index=False));print(g.to_string(index=False))
    if not g.signature_verification.eq(g.expected).all():raise RuntimeError("audit experiment mismatch")
if __name__=="__main__":main()
