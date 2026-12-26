"""Opt-in pinned third-party mirror retrieval. No raw data included in this repository."""
import argparse,hashlib,urllib.request
from pathlib import Path
from decisionlab.retail import SNAPSHOT_SHA
URL="https://raw.githubusercontent.com/aloks1490/Retail-sales-forecasting-using-SARIMAX/0bdef9e618938c1af629a2718d3f8910bd0b2cc4/MRTSSM44000USS_U.S.%20Retail%20and%20Food%20Services%20Sales%20%28Monthly%29.csv"
def main():
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);a=p.parse_args()
    with urllib.request.urlopen(URL,timeout=30) as r:raw=r.read(30000)
    if hashlib.sha256(raw).hexdigest()!=SNAPSHOT_SHA:raise ValueError("mirror snapshot differs; abort")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("xb") as f:f.write(raw)
    print("Verified pinned snapshot",SNAPSHOT_SHA)
if __name__=="__main__":main()
