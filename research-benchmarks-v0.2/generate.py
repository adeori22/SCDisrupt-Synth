"""Reproducible synthetic research benchmarks. Python 3.10+, standard library only."""
from pathlib import Path
import csv, random, math, hashlib, collections, datetime
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

def logistic(x): return 1 / (1 + math.exp(-x))
def split(index, n): return "train" if index < n*.7 else "validation" if index < n*.85 else "test"
def dump(name, rows):
    with (DATA / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
def iso(day): return (datetime.date(2025,1,1)+datetime.timedelta(days=day)).isoformat()

def operations():
    rng = random.Random(2026122601); rows=[]
    for i in range(2400):
        day=i//12; site=i%12
        kind=rng.choice(["order_exception","inventory_reconciliation","shipment_inquiry","vendor_escalation"])
        severity=rng.choices(["low","medium","high"],[.45,.4,.15])[0]
        queue=rng.randint(0,120); staffing=rng.randint(2,18)
        arrivals=rng.randint(2,45); retries=rng.choices(range(5),[.55,.25,.12,.06,.02])[0]
        dependency=rng.choice([0,0,0,1]); age=rng.randint(0,90)
        confidence=round(rng.uniform(.4,.99),3)
        x=-2.9+.042*queue-.16*staffing+.035*arrivals+.37*retries+.85*dependency+.014*age+1.1*(severity=="high")+.35*(severity=="medium")-.8*confidence+.3*(kind=="vendor_escalation")
        breach=int(rng.random()<logistic(x))
        rows.append(dict(case_id=f"OP-{i+1:05}",observation_date=iso(day),site_id=f"SITE-{site+1:02}",case_type=kind,severity=severity,queue_depth=queue,staff_on_shift=staffing,arrivals_last_hour=arrivals,prior_retries=retries,external_dependency=dependency,age_minutes=age,routing_confidence=confidence,sla_breach_next_4h=breach,split=split(day,200)))
    dump("ai_operations_sla.csv",rows); return rows

def digest(event):
    return hashlib.sha256("|".join(str(event[k]) for k in ["shipment_id","sequence","event_type","actor_id","event_date","lot_id","previous_hash"]).encode()).hexdigest()

def traceability():
    rng=random.Random(2026122602); rows=[]
    for i in range(400):
        anomaly=rng.choices(["none","payload_change","previous_hash_change","missing_event"],[.76,.08,.08,.08])[0]
        target=rng.choice([1,2,3]); prev="GENESIS"; events=[]
        for seq,typ in enumerate(["manufacture","dispatch","handover","receipt"]):
            e=dict(shipment_id=f"SHIP-{i+1:05}",sequence=seq,event_type=typ,actor_id=f"ACTOR-{rng.randint(1,28):02}",event_date=iso(i//4+seq),lot_id=f"LOT-{i+1:05}",previous_hash=prev)
            e["event_hash"]=digest(e); prev=e["event_hash"]
            events.append(e)
        if anomaly=="payload_change": events[target]["lot_id"]+="X"
        elif anomaly=="previous_hash_change": events[target]["previous_hash"]="0"*64
        elif anomaly=="missing_event": events.pop(target)
        for e in events:
            e["shipment_integrity_issue"]=int(anomaly!="none"); e["injected_issue_type"]=anomaly; e["split"]=split(i,400); rows.append(e)
    dump("blockchain_traceability_events.csv",rows); return rows

def supply():
    rng=random.Random(2026122603); rows=[]
    for i in range(2400):
        day=i//20
        region=rng.choice(["North America","Europe","East Asia","South Asia","Latin America"])
        category=rng.choice(["electronics","packaging","industrial_parts","apparel","food"])
        supplier=i%80; transit=rng.randint(2,35); stock=rng.randint(1,45)
        reliability=round(rng.uniform(.62,.99),3); forecast=round(rng.uniform(.05,.65),3)
        congestion=round(rng.uniform(0,1),3); alternate=rng.choice([0,1,1])
        backlog=rng.randint(0,30); disruption=rng.choice([0,0,0,0,1])
        x=-2.8+4*(1-reliability)+1.5*congestion+.028*transit+.035*backlog+1.0*disruption+.65*forecast-.55*alternate-.018*stock
        late=int(rng.random()<logistic(x))
        rows.append(dict(order_id=f"PO-{i+1:05}",observation_date=iso(day),supplier_id=f"SUP-{supplier+1:03}",region=region,product_category=category,planned_transit_days=transit,inventory_cover_days=stock,historical_on_time_rate=reliability,forecast_error_rate=forecast,port_congestion_index=congestion,alternate_supplier_available=alternate,open_order_backlog=backlog,regional_disruption_flag=disruption,late_delivery=late,split=split(day,120)))
    dump("supply_chain_delivery_risk.csv",rows); return rows

def audit_chain(events):
    if [e["sequence"] for e in events]!=[0,1,2,3]: return True
    previous="GENESIS"
    for e in events:
        if e["previous_hash"]!=previous or digest(e)!=e["event_hash"]: return True
        previous=e["event_hash"]
    return False

def validate(ops,trace,supply_rows):
    for rows,key,label in [(ops,"case_id","sla_breach_next_4h"),(supply_rows,"order_id","late_delivery")]:
        assert len(rows)==2400 and len({r[key] for r in rows})==2400
        assert {r["split"] for r in rows}=={"train","validation","test"}
        for s in ["train","validation","test"]:
            assert {r[label] for r in rows if r["split"]==s}=={0,1}
        print(key,len(rows),"positive",sum(r[label] for r in rows),"splits",dict(collections.Counter(r["split"] for r in rows)))
    groups=collections.defaultdict(list)
    for e in trace: groups[e["shipment_id"]].append(e)
    assert len(groups)==400
    for events in groups.values():
        assert len({e["split"] for e in events})==1
        assert audit_chain(events)==bool(events[0]["shipment_integrity_issue"])
    print("trace events",len(trace),"shipments",len(groups),"flagged",sum(audit_chain(es) for es in groups.values()),"issues",dict(collections.Counter(es[0]["injected_issue_type"] for es in groups.values())))
    for p in sorted(DATA.glob("*.csv")):
        print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)
if __name__=="__main__": validate(operations(),traceability(),supply())
