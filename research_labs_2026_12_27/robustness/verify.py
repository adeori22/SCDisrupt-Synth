"""Validate deterministic result tables against recorded SHA-256 digests."""
import hashlib,sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parent
folder=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results'
expected=json.loads((BASE/'result_hashes.json').read_text())
failed=[]
for name,digest in expected.items():
    p=folder/name
    ok=p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==digest
    print(f'{name}: {"PASS" if ok else "FAIL"}')
    if not ok:failed.append(name)
if failed:raise SystemExit(1)
