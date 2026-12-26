"""Command-line entry points without hidden data download or reviewer submissions."""
import argparse
from pathlib import Path
import json
from . import __version__
def main():
    p=argparse.ArgumentParser(description="Exploratory research diagnostics (not production or independent validation)")
    p.add_argument("--version",action="version",version=__version__)
    sub=p.add_subparsers(dest="cmd",required=True)
    for c in ["disruption","inventory","ledger","demand"]:sub.add_parser(c)
    ex=sub.add_parser("external-retail",help="Evaluate an authorized local file; never downloads data")
    ex.add_argument("path",type=Path);ex.add_argument("--top-k",type=int,default=20)
    args=p.parse_args()
    if args.cmd=="disruption":
        from .disruption import compare
        data,delta=compare();print(data.to_string(index=False));print(json.dumps(delta))
    elif args.cmd=="inventory":
        from .inventory import compare
        data,delta=compare();print(data.to_string(index=False));print(json.dumps(delta))
    elif args.cmd=="ledger":
        from .ledger import compare
        data=compare();print(data.to_string(index=False))
    elif args.cmd=="demand":
        from .retail import synthetic_demand
        print(synthetic_demand().to_string(index=False))
    elif args.cmd=="external-retail":
        from .retail import ingest,score_external
        if args.top_k<1:p.error("--top-k must be positive")
        print(score_external(ingest(args.path,args.top_k)).to_string(index=False))
if __name__=="__main__":main()
