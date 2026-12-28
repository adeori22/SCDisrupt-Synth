"""Finite authorization model, two objects, atomic batch, replay, revocation, epoch rotation."""
from dataclasses import dataclass,replace
from collections import deque
from pathlib import Path
import argparse,json,csv
@dataclass(frozen=True)
class State:
    epoch:int=0
    requests:int=0
    approvals:tuple=(-1,-1)
    revoked:int=0
    used:int=0
EVENTS=('request0','request1','approve0','approve1','revoke0','revoke1','rotate','commit0','commit1','batch')
MUTANTS=('cross_object','stale_approval','ignore_revoke','replay','partial_batch')
def step(s,e,policy):
    if e=='rotate':return (replace(s,epoch=1),0) if s.epoch==0 else None
    if e=='batch':mask=3
    else: i=int(e[-1]);mask=1<<i
    if e.startswith('request'):
        return (replace(s,requests=s.requests|mask),0) if not s.requests&mask else None
    if e.startswith('approve'):
        if not s.requests&mask or s.revoked&mask or s.approvals[i]==s.epoch:return None
        a=list(s.approvals);a[i]=s.epoch
        return replace(s,approvals=tuple(a)),0
    if e.startswith('revoke'):
        return (replace(s,revoked=s.revoked|mask),0) if s.requests&mask and not s.revoked&mask else None
    allowed=0
    for i in range(2):
        bit=1<<i
        if not mask&bit:continue
        approval=s.approvals[i]
        ok=approval==s.epoch or (policy=='cross_object' and s.approvals[1-i]==s.epoch) or (policy=='stale_approval' and approval>=0)
        if s.requests&bit and ok and (not s.revoked&bit or policy=='ignore_revoke') and (not s.used&bit or policy=='replay'):allowed|=bit
    if allowed!=mask and not (e=='batch' and policy=='partial_batch' and allowed):return None
    return replace(s,used=s.used|allowed),allowed

def oracle(history,event,effect):
    # Independent replay of accepted history; approvals are labeled by object and epoch.
    epoch=0;requested=set();grants=set();revoked=set();consumed=set()
    for e,eff in history:
        if e=='rotate':epoch+=1
        elif e.startswith('request'):requested.add(int(e[-1]))
        elif e.startswith('approve'):grants.add((int(e[-1]),epoch))
        elif e.startswith('revoke'):revoked.add(int(e[-1]))
        else:consumed.update(i for i in range(2) if eff&(1<<i))
    if not effect:return []
    target={0,1} if event=='batch' else {int(event[-1])}
    actual={i for i in range(2) if effect&(1<<i)}
    problems=[]
    if actual!=target:problems.append('atomicity')
    for i in actual:
        if i not in requested:problems.append('request_binding')
        if (i,epoch) not in grants:problems.append('current_object_approval')
        if i in revoked:problems.append('revoked')
        if i in consumed:problems.append('replay')
    return sorted(set(problems))
def explore(policy,depth):
    # Full trace enumeration: no state merging, no omitted accepted prefix within bounds.
    frontier=[(State(),())]; transitions=commits=violations=0; first=None; levels=[]
    for n in range(1,depth+1):
        next_front=[]
        for state,history in frontier:
            for e in EVENTS:
                result=step(state,e,policy)
                if result is None:continue
                new,effect=result;transitions+=1
                if effect:
                    commits+=1;errors=oracle(history,e,effect)
                    if errors:
                        violations+=1
                        if first is None:first={'trace':[{'event':k,'effect_mask':v} for k,v in history+((e,effect),)],'violations':errors}
                if n<depth:next_front.append((new,history+((e,effect),)))
        levels.append(len(next_front) if n<depth else None);frontier=next_front
    return dict(policy=policy,depth=depth,accepted_transitions=transitions,commit_transitions=commits,violations=violations,first_counterexample=first)
def run(out,depth):
    out.mkdir(parents=True,exist_ok=True)
    rows=[explore(p,depth) for p in ('strict',)+MUTANTS]
    (out/'concurrent_governance.json').write_text(json.dumps(rows,indent=2)+'\n')
    with (out/'concurrent_governance_metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['policy','depth','accepted_transitions','commit_transitions','violations'],extrasaction='ignore');w.writeheader();w.writerows(rows)
    assert rows[0]['violations']==0 and rows[0]['commit_transitions']>0
    assert all(r['violations']>0 for r in rows[1:])
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,default=Path('results'));a.add_argument('--depth',type=int,default=7);v=a.parse_args();run(v.out,v.depth)
