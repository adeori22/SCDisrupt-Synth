"""Bounded exhaustive authorization-policy model, not blockchain security verification."""
from dataclasses import dataclass,replace
from itertools import product
from collections import deque
import argparse,csv,json
from pathlib import Path
@dataclass(frozen=True)
class State:
    epoch:int=0
    requested:bool=False
    approval:int=-1
    challenged:bool=False
    resolved:bool=False
    revoked:bool=False
    committed:bool=False
EVENTS=("request","approve_independent","approve_self","challenge","resolve_independent","resolve_self","revoke","rotate","commit")
MUTANTS=("ignore_epoch","ignore_revoke","ignore_challenge","allow_self_approve","allow_self_resolve","allow_no_approval")
def step(s,e,policy="strict"):
    if s.committed:return None
    if e=="request" and not s.requested:return replace(s,requested=True)
    if e=="approve_independent" and s.requested and not s.revoked:return replace(s,approval=s.epoch)
    if e=="approve_self" and s.requested and policy=="allow_self_approve":return replace(s,approval=s.epoch)
    if e=="challenge" and s.requested:return replace(s,challenged=True,resolved=False)
    if e=="resolve_independent" and s.challenged:return replace(s,resolved=True)
    if e=="resolve_self" and s.challenged and policy=="allow_self_resolve":return replace(s,resolved=True)
    if e=="revoke" and s.requested and not s.revoked:return replace(s,revoked=True)
    if e=="rotate" and s.epoch<1:return replace(s,epoch=s.epoch+1)
    if e=="commit" and s.requested:
        valid_approval=(s.approval==s.epoch or (policy=="ignore_epoch" and s.approval>=0) or policy=="allow_no_approval")
        if valid_approval and (not s.revoked or policy=="ignore_revoke") and (not s.challenged or s.resolved or policy=="ignore_challenge"):
            return replace(s,committed=True)
    return None
# Independent trace oracle checks legal approval, current epoch, revocation and challenge resolution.
def trace_violation(trace):
    req=False; epoch=0; approval=-1; revoked=False; open_challenge=False
    for e in trace:
        if e=="request":req=True
        elif e=="rotate":epoch+=1
        elif e=="approve_independent":approval=epoch
        elif e=="challenge":open_challenge=True
        elif e=="resolve_independent":open_challenge=False
        elif e=="revoke":revoked=True
        elif e=="commit":
            problems=[]
            if not req:problems.append("no_request")
            if approval!=epoch:problems.append("no_current_independent_approval")
            if revoked:problems.append("revoked")
            if open_challenge:problems.append("unresolved_challenge")
            return problems
    return []
def explore(policy,max_depth=7):
    # Enumerate all legal event traces up to depth; no deduplication by state (oracle history matters).
    frontier=[(State(),())]; transitions=0; commits=0; bad=0; first=None; reasons={}; levels=[]
    for depth in range(1,max_depth+1):
        nxt=[]
        for state,tr in frontier:
            for e in EVENTS:
                v=step(state,e,policy)
                if v is None:continue
                transitions+=1; trace=tr+(e,)
                if v.committed:
                    commits+=1; errs=trace_violation(trace)
                    if errs:
                        bad+=1
                        for x in errs:reasons[x]=reasons.get(x,0)+1
                        if first is None:first={"trace":trace,"violations":errs}
                else:nxt.append((v,trace))
        levels.append(len(nxt));frontier=nxt
    return {"policy":policy,"depth":max_depth,"accepted_transitions":transitions,"commit_traces":commits,"violating_commit_traces":bad,"violation_reasons":reasons,"first_counterexample":first,"nonterminal_prefixes_by_depth":levels}
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",default="results");p.add_argument("--depth",type=int,default=7);a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True); rows=[explore(x,a.depth) for x in ("strict",)+MUTANTS]
    (out/"governance_exhaustive.json").write_text(json.dumps(rows,indent=2)+"\n")
    with (out/"governance_metrics.csv").open("w",newline="") as f:
        keys=["policy","depth","accepted_transitions","commit_traces","violating_commit_traces"]
        w=csv.DictWriter(f,fieldnames=keys,extrasaction="ignore");w.writeheader();w.writerows(rows)
if __name__=="__main__":main()
