"""Grouped-window diagnostic comparison; development holdout only."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import average_precision_score
from .common import load,validate_group_split,select_threshold,metrics,bootstrap_difference
def assemble(frame):
    validate_group_split(frame,"window_id","disruption_next_7d")
    if frame.groupby("window_id").source_type.nunique().min()!=4 or not frame.groupby("window_id").size().eq(4).all():
        raise ValueError("Expected four unique sources per window")
    frame=frame.sort_values(["window_id","source_type"])
    w=frame.groupby("window_id").agg(text=("signal_text"," ".join),sector=("sector","first"),
        congestion_index=("congestion_index","first"),inventory_buffer_days=("inventory_buffer_days","first"),
        y=("disruption_next_7d","first"),split=("split","first"))
    for col in ["congestion_index","inventory_buffer_days","sector"]:
        if frame.groupby("window_id")[col].nunique().max()!=1:raise ValueError(f"Inconsistent {col}")
    return w
def compare(frame=None):
    frame=load("disruption_template_holdout") if frame is None else frame.copy()
    w=assemble(frame)
    tr,va,te=[w[w.split==s] for s in ("train","validation","test")]
    numeric=["congestion_index","inventory_buffer_days"]
    rows=[];probs={}
    def record(name,pv,pt):
        t=select_threshold(va.y,pv)
        rows.append(dict(model=name,**metrics(te.y,pt,t)));probs[name]=pt
    record("training prevalence",np.full(len(va),tr.y.mean()),np.full(len(te),tr.y.mean()))
    def fit(name,prep):
        m=make_pipeline(prep,LogisticRegression(max_iter=1500,random_state=42))
        m.fit(tr,tr.y)
        record(name,m.predict_proba(va)[:,1],m.predict_proba(te)[:,1])
    def text():return TfidfVectorizer(ngram_range=(1,2),min_df=2)
    fit("text only",ColumnTransformer([("text",text(),"text")]))
    fit("numeric only",ColumnTransformer([("numeric",StandardScaler(),numeric)]))
    fit("text and numeric",ColumnTransformer([("text",text(),"text"),("numeric",StandardScaler(),numeric)]))
    # Each source model uses same windows and target, retaining identical split assignments.
    for source in sorted(frame.source_type.unique()):
        ss=frame[frame.source_type==source].set_index("window_id").reindex(w.index)
        m=make_pipeline(text(),LogisticRegression(max_iter=1500,random_state=42))
        m.fit(ss.loc[tr.index,"signal_text"],tr.y)
        record(f"single source: {source}",m.predict_proba(ss.loc[va.index,"signal_text"])[:,1],m.predict_proba(ss.loc[te.index,"signal_text"])[:,1])
    delta=bootstrap_difference(te.y,probs["text and numeric"],probs["numeric only"],average_precision_score)
    return pd.DataFrame(rows),delta
