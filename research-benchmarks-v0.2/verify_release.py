"""Verify release CSV bytes and row counts against frozen catalog.json."""
from pathlib import Path
import csv, hashlib, json
root=Path(__file__).resolve().parent
entries=json.loads((root/'catalog.json').read_text())
assert len(entries)==9
for e in entries:
    p=root/'data'/(e['dataset']+'.csv')
    actual=hashlib.sha256(p.read_bytes()).hexdigest()
    if actual!=e['sha256']: raise SystemExit(f'Hash mismatch: {p.name}')
    with p.open(newline='',encoding='utf-8') as f:
        rows=sum(1 for _ in csv.DictReader(f))
    if rows!=e['rows']: raise SystemExit(f'Row count mismatch: {p.name}')
    print(f'PASS {p.name}: {rows} rows, SHA-256 verified')
print(f'PASS {len(entries)} artifacts, {sum(e["rows"] for e in entries)} total rows')
