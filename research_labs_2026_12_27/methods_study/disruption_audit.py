"""Leakage/identifiability audit of the existing synthetic SCDisrupt-Synth v1 dataset.

No claim of reproducing SupplyBERT, no transformer training. All models operate
on one prediction window; prohibited future labels/metadata never enter features.
"""
import argparse,csv,hashlib,json,re
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import balanced_accuracy_score,average_precision_score,brier_score_loss,roc_auc_score,log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from scipy.sparse import hstack,csr_matrix

SOURCE_SHA="7a5023d28a77086058003b6d3c4e964d5e436d4158fadd4623a9c0ce05e484c3"
SOURCES=("news","social_media","supplier_communication","financial_report")

def template(text):
    return re.sub(r"\s+"," ",text.split(" Sector context:",1)[0].strip().lower())

def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SOURCE_SHA: raise ValueError("source bytes differ from audited version")
    groups=defaultdict(list)
    for r in csv.DictReader(path.open(newline="")):groups[r["window_id"]].append(r)
    windows=[]
    for key,rows in sorted(groups.items()):
        if len(rows)!=4 or set(r['source_type'] for r in rows)!=set(SOURCES):raise ValueError("unexpected source structure")
        for c in ("disruption_imminent","disruption_category","observation_date","split"):
            if len(set(r[c] for r in rows))!=1:raise ValueError("inconsistent window "+c)
        dd={r["source_type"]:r for r in rows}
        windows.append({"id":key,"y":int(rows[0]["disruption_imminent"]),"category":rows[0]["disruption_category"],"date":rows[0]["observation_date"],"split":rows[0]["split"],"text":{k:dd[k]["signal_text"] for k in SOURCES},"score":{k:float(dd[k]["source_signal_score"]) for k in SOURCES}})
    return windows

def components(windows):
    parents={r["id"]:r["id"] for r in windows}
    def find(k):
        while parents[k]!=k:parents[k]=parents[parents[k]];k=parents[k]
        return k
    seen={}
    for w in windows:
        for txt in w["text"].values():
            sig=template(txt)
            if sig in seen:parents[find(w["id"])]=find(seen[sig])
            else:seen[sig]=w["id"]
    gr=defaultdict(list)
    for w in windows:gr[find(w["id"])].append(w)
    return list(gr.values())

def splits(w):
    train=[x for x in w if x["split"] in ("train","validation")]
    test=[x for x in w if x["split"]=="test"]
    yield "provided_split",train,test
    ordered=sorted(w,key=lambda x:(x["date"],x["id"]))
    yield "chronological_80_20",ordered[:480],ordered[480:]
    neg=[x for x in ordered if x["y"]==0]; cut=int(.75*len(neg))
    for category in sorted({x["category"] for x in w if x["y"]}):
        yield "leave_positive_category_"+category,neg[:cut]+[x for x in w if x["y"] and x["category"]!=category],neg[cut:]+[x for x in w if x["y"] and x["category"]==category]

def texts(w,sources):return [" ".join(x["text"][k] for k in sources) for x in w]
def scores(w,sources):return np.asarray([[x["score"][k] for k in sources] for x in w])
def prob(train,test,model,sources=SOURCES):
    y=np.array([x["y"] for x in train])
    if model=="prevalence":
        clf=DummyClassifier(strategy="prior").fit(np.zeros((len(y),1)),y);return clf.predict_proba(np.zeros((len(test),1)))[:,1]
    if model=="score_only":
        return make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=0)).fit(scores(train,sources),y).predict_proba(scores(test,sources))[:,1]
    vec=TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True)
    a=vec.fit_transform(texts(train,sources));b=vec.transform(texts(test,sources))
    if model=="text_plus_score":
        scaler=StandardScaler();a=hstack((a,csr_matrix(scaler.fit_transform(scores(train,sources)))));b=hstack((b,csr_matrix(scaler.transform(scores(test,sources)))))
    return LogisticRegression(max_iter=1000,random_state=0).fit(a,y).predict_proba(b)[:,1]

def metrics(test,p):
    y=np.array([x["y"] for x in test]);pred=p>=.5
    return {"balanced_accuracy":balanced_accuracy_score(y,pred),"average_precision":average_precision_score(y,p),"roc_auc":roc_auc_score(y,p),"brier":brier_score_loss(y,p),"log_loss":log_loss(y,p),"positive_rate":float(y.mean()),"predicted_positive_rate":float(pred.mean())}

def audit(train,test):
    prior={template(t) for w in train for t in w["text"].values()}
    labels=Counter(x["y"] for x in test)
    return {"train_windows":len(train),"test_windows":len(test),"test_positives":labels[1],"test_negatives":labels[0],"shared_templates":len(prior & {template(t) for w in test for t in w["text"].values()}),"test_source_rows_seen_fraction":sum(template(t) in prior for w in test for t in w["text"].values())/(len(test)*4),"test_windows_any_seen_fraction":sum(any(template(t) in prior for t in w["text"].values()) for w in test)/len(test)}

def save(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument("--data",required=True,type=Path);p.add_argument("--out",type=Path,default=Path(__file__).parent/"results");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    w=load(a.data);gr=components(w)
    meta={"windows":len(w),"source_rows":len(w)*4,"normalized_templates":len({template(t) for x in w for t in x["text"].values()}),"components":len(gr),"component_details":[{"windows":len(x),"positive":sum(v["y"] for v in x),"categories":sorted(set(v["category"] for v in x))} for x in sorted(gr,key=len,reverse=True)],"all_negative_one_component":sum(any(v["y"]==0 for v in x) for x in gr)==1,"sha256":SOURCE_SHA,"interpretation":"Strict template-disjoint supervised train/test with both classes in both sets is impossible on this snapshot; category holdout shares negative templates. Scores are synthetic inputs; possible generator shortcut. No real events assessed."}
    (a.out/"disruption_structure.json").write_text(json.dumps(meta,indent=2)+"\n")
    rows=[];split_rows=[]
    for name,tr,te in splits(w):
        assert not set(x["id"] for x in tr)&set(x["id"] for x in te)
        split_rows.append({"split":name,**audit(tr,te)})
        for model in ("prevalence","text_only","score_only","text_plus_score"):
            rows.append({"split":name,"model":model,"sources":"all",**metrics(te,prob(tr,te,model))})
        if name in ("provided_split","chronological_80_20"):
            for s in SOURCES:
                rows.append({"split":name,"model":"text_only","sources":s,**metrics(te,prob(tr,te,"text_only",(s,)))})
    save(a.out/"disruption_splits.csv",split_rows);save(a.out/"disruption_metrics.csv",rows)
    print(f"{len(w)} windows; {len(gr)} template components; {len(rows)} model comparisons; {len(split_rows)} splits")
if __name__=="__main__":main()
