import argparse,json
from pathlib import Path
from impactlab.bundle import verify_bundle
def main():
    p=argparse.ArgumentParser(description="Verify a fictional checkpoint bundle against separately trusted keys");p.add_argument("--bundle",type=Path,required=True);p.add_argument("--trust",type=Path,required=True);a=p.parse_args()
    ok=verify_bundle(json.loads(a.bundle.read_text()),json.loads(a.trust.read_text()))
    print(json.dumps({"verified":ok,"boundary":"Signature and checkpoint consistency only; no independent identity, freshness, security or authorship claim."}))
    return 0 if ok else 1
if __name__=="__main__":raise SystemExit(main())
