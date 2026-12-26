"""Independent review scaffold. Does NOT encode or replace the frozen COAIGF rulebook."""
from dataclasses import dataclass
import pandas as pd
from sklearn.metrics import cohen_kappa_score
TIERS=("A","B","C","D","E")
FIELDS=("scenario_id","reviewer_id","specification_version","response_tier","rule_ids","rationale","authority","uncertainty_note")
@dataclass(frozen=True)
class Review:
    scenario_id:str
    reviewer_id:str
    specification_version:str
    response_tier:str
    rule_ids:str
    rationale:str
    authority:str
    uncertainty_note:str
    def validate(self,known_scenarios,expected_version,authorized_rules=None):
        if any(not isinstance(getattr(self,k),str) or not getattr(self,k).strip() for k in FIELDS):raise ValueError("All review fields required")
        if self.scenario_id not in known_scenarios:raise ValueError("Unknown scenario")
        if self.specification_version!=expected_version:raise ValueError("Version mismatch")
        if self.response_tier not in TIERS:raise ValueError("Unknown tier")
        if authorized_rules is not None and not set(self.rule_ids.split())<=set(authorized_rules):raise ValueError("Unknown rule ID")
        return self
def blank_template(scenarios,expected_version,reviewer_id):
    return pd.DataFrame([{**dict.fromkeys(FIELDS,""),"scenario_id":s,"reviewer_id":reviewer_id,"specification_version":expected_version} for s in scenarios],columns=FIELDS)
def compare_reviewers(a,b,known_scenarios,expected_version,authorized_rules=None):
    def normalize(f):
        if f.reviewer_id.nunique()!=1 or f.scenario_id.duplicated().any():raise ValueError("One unique rating per scenario per reviewer")
        for r in f.to_dict("records"): Review(**{k:r[k] for k in FIELDS}).validate(known_scenarios,expected_version,authorized_rules)
        return f
    a,b=normalize(a),normalize(b)
    if a.reviewer_id.iloc[0]==b.reviewer_id.iloc[0]:raise ValueError("Distinct reviewer IDs required")
    m=a.merge(b,on="scenario_id",suffixes=("_a","_b"))
    if m.empty:raise ValueError("No paired cases")
    ai=m.response_tier_a.map(TIERS.index);bi=m.response_tier_b.map(TIERS.index)
    k=cohen_kappa_score(ai,bi,labels=list(range(5)),weights="quadratic") if len(set(ai)|set(bi))>1 else None
    return dict(paired=len(m),only_a=len(a)-len(m),only_b=len(b)-len(m),exact_agreement=float((ai==bi).mean()),within_one_tier=float((abs(ai-bi)<=1).mean()),quadratic_weighted_kappa=None if k is None or pd.isna(k) else float(k),disagreements=m.loc[ai!=bi,"scenario_id"].tolist())
