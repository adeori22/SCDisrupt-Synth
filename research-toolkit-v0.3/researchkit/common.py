from pathlib import Path
import os
import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, average_precision_score, roc_auc_score, brier_score_loss, f1_score

ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get("RESEARCH_DATA_DIR", ROOT.parent/"research-benchmarks-v0.2"/"data"))
def load(name):
    return pd.read_csv(DATA/f"{name}.csv")
def validate_group_split(frame,group,label=None):
    if frame.groupby(group).split.nunique().max()!=1:
        raise ValueError(f"Split leakage in {group}")
    if label and frame.groupby(group)[label].nunique().max()!=1:
        raise ValueError("Inconsistent label in group")
    return frame

def expected_calibration_error(y,p,bins=10):
    y,p=np.asarray(y),np.asarray(p)
    if not len(y) or len(y)!=len(p) or not np.all(np.isfinite(p)) or np.any((p<0)|(p>1)):
        raise ValueError("Invalid probabilities")
    index=np.minimum((p*bins).astype(int),bins-1)
    return float(sum(np.mean(index==i)*abs(np.mean(y[index==i])-np.mean(p[index==i])) for i in range(bins) if np.any(index==i)))

def select_threshold(y,p):
    # Tune on validation only; deterministic tie-break closest to 0.5.
    candidates=np.linspace(.05,.95,19)
    return float(max(candidates,key=lambda t:(balanced_accuracy_score(y,p>=t),-abs(t-.5))))
def metrics(y,p,threshold):
    y,p=np.asarray(y),np.asarray(p)
    pred=p>=threshold
    return dict(n=len(y),positive=int(y.sum()),threshold=threshold,balanced_accuracy=float(balanced_accuracy_score(y,pred)),
                average_precision=float(average_precision_score(y,p)),roc_auc=float(roc_auc_score(y,p)) if len(set(y))==2 else None,
                brier=float(brier_score_loss(y,p)),ece=expected_calibration_error(y,p),f1=float(f1_score(y,pred,zero_division=0)))
def bootstrap_difference(y,a,b,score,reps=1000,seed=63):
    """Paired resampling of independent evaluation units, conditional on trained models."""
    y,a,b=map(np.asarray,(y,a,b));r=np.random.default_rng(seed)
    values=[]
    for _ in range(reps):
        i=r.integers(0,len(y),len(y))
        if len(np.unique(y[i]))==2: values.append(score(y[i],a[i])-score(y[i],b[i]))
    return dict(estimate=float(score(y,a)-score(y,b)),p025=float(np.quantile(values,.025)),p975=float(np.quantile(values,.975)),resamples=len(values))
