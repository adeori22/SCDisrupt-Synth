"""Toy hash-chain integrity check, not authentication or blockchain consensus."""
import hashlib
import pandas as pd
from .common import load,validate_group_split
FIELDS=["shipment_id","sequence","event_type","actor_id","event_date","lot_id","previous_hash"]
def digest(event):
    return hashlib.sha256("|".join(str(event[k]) for k in FIELDS).encode()).hexdigest()
def audit(events):
    records=sorted(events,key=lambda x:x["sequence"])
    if [e["sequence"] for e in records]!=[0,1,2,3]:return False,"sequence mismatch"
    prev="GENESIS"
    for e in records:
        if e["previous_hash"]!=prev:return False,"previous hash mismatch"
        if digest(e)!=e["event_hash"]:return False,"payload hash mismatch"
        prev=e["event_hash"]
    return True,"consistent chain (not authenticity)"
def rewrite_example(events):
    """Demonstrate limitation on toy data: changed payload with recomputed full chain."""
    rows=[dict(x) for x in sorted(events,key=lambda x:x["sequence"])]
    rows[1]["lot_id"]+="X"
    prev="GENESIS"
    for e in rows:
        e["previous_hash"]=prev;e["event_hash"]=digest(e);prev=e["event_hash"]
    return rows
def compare(frame=None):
    d=load("blockchain_traceability_events").fillna("") if frame is None else frame.copy()
    validate_group_split(d,"shipment_id","shipment_integrity_issue")
    rows=[]
    for k,g in d[d.split=="test"].groupby("shipment_id"):
        ok,why=audit(g.to_dict("records"));rows.append(dict(shipment_id=k,label=int(g.shipment_integrity_issue.iloc[0]),flag=int(not ok),reason=why,fault_type=g.injected_issue_type.iloc[0]))
    return pd.DataFrame(rows)
