"""Exploratory stress checks on previously used synthetic test sets; unconfirmed external validity."""
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(os.environ.get("RESEARCH_TOOLKIT_DIR",ROOT.parent/"research-toolkit-v0.3"))))
from researchkit.common import load,metrics,select_threshold
from researchkit.disruption import assemble
from researchkit.inventory import train_policies,per_case_cost

def source_stress(frame):
    w=assemble(frame)
    tr,va,te=[w[w.split==s].copy() for s in ("train","validation","test")]
    prep=ColumnTransformer([("text",TfidfVectorizer(ngram_range=(1,2),min_df=2),"text"),("numeric",StandardScaler(),["congestion_index","inventory_buffer_days"])])
    m=make_pipeline(prep,LogisticRegression(max_iter=1500,random_state=42)).fit(tr,tr.y)
    t=select_threshold(va.y,m.predict_proba(va)[:,1])
    rows=[]
    rng=np.random.default_rng(2026)
    raw=frame[frame.window_id.isin(te.index)].sort_values(["window_id","source_type"])
    cases={"all sources":te.text}
    for src in sorted(raw.source_type.unique()):
        cases[f"without {src}"]=raw[raw.source_type!=src].groupby("window_id").signal_text.agg(" ".join).reindex(te.index,fill_value="")
    cases["no text"]=pd.Series("",index=te.index)
    # Missing text independent of outcome: deterministic mask on original rows.
    for rate in [.25,.5,.75]:
        keep=rng.random(len(raw))>=rate
        cases[f"random missing {rate:.0%}"]=raw[keep].groupby("window_id").signal_text.agg(" ".join).reindex(te.index,fill_value="")
    for name,text in cases.items():
        x=te.copy(); x["text"]=text
        p=m.predict_proba(x)[:,1]
        rows.append(dict(scenario=name,**metrics(te.y,p,t)))
    return pd.DataFrame(rows)
def inventory_heterogeneity(frame):
    te,policies,k=train_policies(frame)
    b=per_case_cost(te,policies["validation buffer"])[0]
    m=per_case_cost(te,policies["conditional quantile"])[0]
    d=pd.DataFrame({"group":te.supplier_id.to_numpy(),"buffer_cost":b,"quantile_cost":m,"delta":b-m})
    g=d.groupby("group").agg(n=("delta","size"),buffer_cost=("buffer_cost","mean"),quantile_cost=("quantile_cost","mean"),mean_reduction=("delta","mean")).reset_index()
    return g
def main():
    a=source_stress(load("disruption_template_holdout"))
    b=inventory_heterogeneity(load("inventory_decision_challenge"))
    (ROOT/"results").mkdir(exist_ok=True)
    a.to_csv(ROOT/"results"/"source_stress.csv",index=False,float_format="%.6f")
    b.to_csv(ROOT/"results"/"inventory_group_results.csv",index=False,float_format="%.6f")
    print(a[["scenario","n","average_precision","balanced_accuracy"]].to_string(index=False))
    print("Inventory groups:",len(b),"positive:",int((b.mean_reduction>0).sum()),"negative:",int((b.mean_reduction<0).sum()),"ties:",int((b.mean_reduction==0).sum()))
if __name__=="__main__":main()
