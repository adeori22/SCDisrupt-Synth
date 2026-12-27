"""New AI-assisted exploratory diagnostics; not a reproduction of any published paper.
Run: python run_validation.py --data /path/to/scdisrupt_synth_v1.csv --out results
No external services, company data, or credentials required.
"""
import argparse, hashlib, json, platform, re
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, average_precision_score, brier_score_loss
from sklearn.pipeline import make_pipeline

def blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()

def metrics(y,prob,t):
    return dict(balanced_accuracy=balanced_accuracy_score(y,prob>=t),average_precision=average_precision_score(y,prob),brier=brier_score_loss(y,prob))
def threshold(y,p):
    return float(max(np.linspace(.05,.95,91),key=lambda t:balanced_accuracy_score(y,p>=t)))

def data_audit(path,out):
    d=pd.read_csv(path)
    assert len(d)==2400 and d.window_id.nunique()==600
    assert d.groupby("window_id").source_type.nunique().eq(4).all() and d.groupby("window_id").size().eq(4).all()
    assert d.groupby("window_id").disruption_imminent.nunique().eq(1).all()
    assert d.groupby("window_id").split.nunique().eq(1).all()
    d["template"]=d.signal_text.str.split(" Sector context:",regex=False).str[0].str.strip().str.lower()
    w=d.groupby("window_id").agg(y=("disruption_imminent","first"),split=("split","first"),industry=("industry","first"),date=("observation_date","first"),text=("signal_text",lambda s:" ".join(s)),score=("source_signal_score","mean")).reset_index()
    train=w.split.eq("train");val=w.split.eq("validation");test=w.split.eq("test")
    assert w[train].date.max()<w[val].date.min()<w[test].date.min()
    train_templates=set(d.loc[d.split.eq("train"),"template"])
    overlap=float(d.loc[d.split.eq("test"),"template"].isin(train_templates).mean())
    # Do not treat the supplied synthetic source score as an independent input:
    # score-only is a leakage diagnostic, not a practical prediction claim.
    models={
        "text_only":(make_pipeline(TfidfVectorizer(ngram_range=(1,2)),LogisticRegression(max_iter=1000)),w.text),
        "synthetic_score_only":(LogisticRegression(max_iter=1000),w[["score"]]),
    }
    rows=[]
    for name,(m,X) in models.items():
        m.fit(X[train],w.y[train]);pv=m.predict_proba(X[val])[:,1];t=threshold(w.y[val],pv)
        pt=m.predict_proba(X[test])[:,1];rows.append(dict(model=name,threshold=t,n=int(test.sum()),positives=int(w.y[test].sum()),**metrics(w.y[test],pt,t)))
    p=np.full(int(test.sum()),w.y[train].mean())
    rows.append(dict(model="constant_train_prevalence",threshold=.5,n=int(test.sum()),positives=int(w.y[test].sum()),**metrics(w.y[test],p,.5)))
    # Negative control: fitted text model receives shuffled TRAIN labels only.
    for seed in range(10):
        m=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),LogisticRegression(max_iter=1000))
        m.fit(w.text[train],np.random.default_rng(seed).permutation(w.y[train].to_numpy()))
        pv=m.predict_proba(w.text[val])[:,1];t=threshold(w.y[val],pv)
        rows.append(dict(model=f"shuffled_train_labels_{seed}",threshold=t,n=int(test.sum()),positives=int(w.y[test].sum()),**metrics(w.y[test],m.predict_proba(w.text[test])[:,1],t)))
    pd.DataFrame(rows).to_csv(out/"disruption_diagnostics.csv",index=False)
    report={"git_blob_sha1":blob(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"rows":len(d),"windows":len(w),"sources":sorted(d.source_type.unique()),"split_counts":w.groupby("split").size().to_dict(),"test_positive_windows":int(w.y[test].sum()),"normalized_test_template_overlap":overlap,"unique_train_templates":len(train_templates),"unique_test_templates":int(d.loc[d.split.eq("test"),"template"].nunique()),"interpretation":"Original synthetic dataset, reused holdout; high template overlap and generated scores can encode labels. No independent generalization or reproduction of SupplyBERT."}
    (out/"dataset_audit.json").write_text(json.dumps(report,indent=2))
    return report

def govern(out):
    rows=[]
    # Ground truth sampled first; noisy evidence and reviewer judgements generated independently
    # conditional on truth. This is a toy decision process, not independently annotated human cases.
    for seed in range(20):
        rng=np.random.default_rng(seed);n=2000
        truth=rng.random(n)<.65
        base=rng.random((n,3))<.9
        votes=np.where(base,truth[:,None],~truth[:,None])
        high_risk=rng.random(n)<.30
        for adversarial_fraction in [0,.15,.30]:
            # Correlated errors: evidence sources 0 and 1 share a manipulated upstream input.
            corrupt=rng.random(n)<adversarial_fraction
            sources=votes.copy();sources[corrupt,:2]=True
            # third source independent under model assumptions; reviewer error 8%
            reviewer_correct=rng.random(n)<.92
            human=np.where(reviewer_correct,truth,~truth)
            for policy in ["majority_auto","unanimity_then_review","high_risk_approval_review"]:
                if policy=="majority_auto":
                    decision=sources.sum(axis=1)>=2;escalate=np.zeros(n,bool)
                elif policy=="unanimity_then_review":
                    escalate=(sources.sum(axis=1)!=0)&(sources.sum(axis=1)!=3)
                    decision=np.where(escalate,human,sources.all(axis=1))
                else:
                    # Review conflicting evidence and high-risk approvals, independently of recommendation.
                    decision=sources[:,2] & (sources[:,0] | sources[:,1])
                    escalate=(~((sources[:,2]==sources[:,0])&(sources[:,2]==sources[:,1]))) | (high_risk & sources.all(axis=1))
                    decision=np.where(escalate,human,decision)
                false_approval=((decision)&(~truth)).sum()/(~truth).sum()
                false_denial=((~decision)&truth).sum()/truth.sum()
                rows.append(dict(seed=seed,adversarial_fraction=adversarial_fraction,policy=policy,n=n,false_approval_rate=false_approval,false_denial_rate=false_denial,review_fraction=escalate.mean()))
    df=pd.DataFrame(rows);df.to_csv(out/"governance_seed_results.csv",index=False)
    summary=df.groupby(["adversarial_fraction","policy"])[["false_approval_rate","false_denial_rate","review_fraction"]].agg(["mean","std"])
    summary.to_csv(out/"governance_summary.csv")
    return summary

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--data",type=Path,required=True);ap.add_argument("--out",type=Path,default=Path("results"));a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    print(json.dumps(data_audit(a.data,a.out),indent=2));print(govern(a.out).to_string())
    (a.out/"environment.json").write_text(json.dumps({"python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__,"scikit_learn":sklearn.__version__},indent=2))
if __name__=="__main__":main()
