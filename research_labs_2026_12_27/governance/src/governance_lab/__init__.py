"""New AI-assisted exploratory policy evaluation, not blockchain verification."""
from dataclasses import dataclass
from random import Random
from math import isfinite
POLICIES=("majority","unanimity","source_diversity","risk_review","evidence_aware")
SCENARIOS=("independent","correlated","provenance_error","review_error","high_risk","distribution_shift")
@dataclass(frozen=True)
class Case:
    truth: bool
    votes: tuple
    groups: tuple
    provenance: bool
    high_risk: bool
    human_vote: bool
    def __post_init__(self):
        if len(self.votes)!=3 or any(v not in (-1,0,1) for v in self.votes):raise ValueError("votes must be -1,0,1")
        if len(self.groups)!=3 or any(not isinstance(g,str) or not g for g in self.groups):raise ValueError("invalid source groups")
        if any(type(v) is not bool for v in (self.truth,self.provenance,self.high_risk,self.human_vote)):raise ValueError("boolean inputs required")
def decide(c, policy):
    """Return (approve/deny/defer, sent_to_review). Simulated review is fallible."""
    if policy not in POLICIES:raise ValueError("unknown policy")
    yes=sum(v==1 for v in c.votes)
    no=sum(v==-1 for v in c.votes)
    groups=len({g for g,v in zip(c.groups,c.votes) if v==1})
    if policy=="majority":return ("approve" if yes>=2 else "deny" if no>=2 else "defer",False)
    if policy=="unanimity":return ("approve" if yes==3 else "deny" if no>=2 else "defer",False)
    if policy=="source_diversity":return ("approve" if groups>=2 else "deny" if no>=2 else "defer",False)
    if policy=="risk_review":
        if yes>=2 and c.high_risk:return ("approve" if c.human_vote else "deny",True)
        return decide(c,"majority")
    if no>=2:return ("deny",False)
    if yes<2:return ("defer",False)
    if not c.provenance:return ("defer",False)
    if groups<2:return ("defer",False)
    if c.high_risk:return ("approve" if c.human_vote else "deny",True)
    return ("approve",False)
def cases(scenario, seed, n=500):
    if scenario not in SCENARIOS or n<1:raise ValueError("invalid scenario/count")
    rng=Random(seed)
    for i in range(n):
        truth=rng.random()<(.35 if scenario=="distribution_shift" else .55)
        high=rng.random()<(.8 if scenario=="high_risk" else .35)
        linked=rng.random()<(.55 if scenario=="correlated" else .15)
        err=.30 if scenario=="distribution_shift" else .12
        def vote():
            if rng.random()<.04:return 0
            return 1 if truth!=(rng.random()<err) else -1
        v1=vote();v2=v1 if linked else vote();v3=vote()
        groups=("A","A" if linked else "B","C")
        # Provenance is a noisy observation, not an independent ground-truth oracle.
        prov=rng.random()<(.6 if scenario=="provenance_error" else .9)
        hum=truth!=(rng.random()<(.32 if scenario=="review_error" else .08))
        yield Case(truth,(v1,v2,v3),groups,prov,high,hum)
def evaluate(cases, policy):
    cases=list(cases)
    if not cases:raise ValueError("empty cases")
    counts=dict(cases=len(cases),true_positive=0,true_negative=0,false_approval=0,false_denial=0,defer_positive=0,defer_negative=0,reviews=0,negative_truth=0,positive_truth=0)
    for c in cases:
        action,review=decide(c,policy)
        counts["reviews"]+=review
        counts["positive_truth" if c.truth else "negative_truth"]+=1
        if action=="approve":counts["true_positive" if c.truth else "false_approval"]+=1
        elif action=="deny":counts["false_denial" if c.truth else "true_negative"]+=1
        else:counts["defer_positive" if c.truth else "defer_negative"]+=1
    n=len(cases); neg=counts["negative_truth"];pos=counts["positive_truth"]
    counts.update(false_approval_rate=counts["false_approval"]/neg if neg else None,false_denial_rate=counts["false_denial"]/pos if pos else None,defer_rate=(counts["defer_positive"]+counts["defer_negative"])/n,review_rate=counts["reviews"]/n,coverage=1-(counts["defer_positive"]+counts["defer_negative"])/n)
    return counts
