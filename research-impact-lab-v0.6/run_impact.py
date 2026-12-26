from pathlib import Path
import argparse,json
import pandas as pd
from impactlab.mobility import ingest,analyze
from impactlab.witness import experiment
ROOT=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("--bike",type=Path,required=True);p.add_argument("--output",type=Path,default=ROOT/"results");a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True);r,b,c,m=analyze(ingest(a.bike));w=pd.DataFrame(experiment())
    for name,x in [("mobility_forecasts",r),("mobility_paired_intervals",b),("capacity_proxy_costs",c),("witness_quorum",w)]:x.to_csv(a.output/(name+".csv"),index=False,float_format="%.6f")
    (a.output/"mobility_metadata.json").write_text(json.dumps(m,indent=2)+"\n")
    print(m);print(r.to_string(index=False));print(b.to_string(index=False));print(c.to_string(index=False));print(w.to_string(index=False))
    if not w.verified.eq(w.expected).all():raise RuntimeError("unexpected witness outcomes")
if __name__=="__main__":main()
