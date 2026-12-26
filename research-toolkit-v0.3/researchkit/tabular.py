"""Classification diagnostics on synthetic SLA, delivery, and review data."""
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from .common import load,metrics,select_threshold
TASKS={
"ai_operations_sla":("sla_breach_next_4h",["case_type","severity","queue_depth","staff_on_shift","arrivals_last_hour","prior_retries","external_dependency","age_minutes","routing_confidence"]),
"supply_chain_delivery_risk":("late_delivery",["region","product_category","planned_transit_days","inventory_cover_days","historical_on_time_rate","forecast_error_rate","port_congestion_index","alternate_supplier_available","open_order_backlog","regional_disruption_flag"]),
"review_integrity_signals":("synthetic_suspicious_review",["verified_booking","account_age_days","prior_review_count","reviews_last_hour","text_similarity_index"])}
def compare(task):
    y,f=TASKS[task];d=load(task);tr,va,te=[d[d.split==s] for s in ("train","validation","test")]
    cat=[c for c in f if d[c].dtype=="object"];num=[c for c in f if c not in cat]
    def prep(scale=True):
        return ColumnTransformer([("n",StandardScaler() if scale else "passthrough",num),("c",OneHotEncoder(handle_unknown="ignore",sparse_output=False),cat)])
    rows=[]
    def record(name,pv,pt):rows.append(dict(dataset=task,model=name,**metrics(te[y],pt,select_threshold(va[y],pv))))
    record("training prevalence",np.full(len(va),tr[y].mean()),np.full(len(te),tr[y].mean()))
    for name,clf in [("logistic",LogisticRegression(max_iter=1000,random_state=42)),("gradient boosting",HistGradientBoostingClassifier(max_iter=100,min_samples_leaf=20,random_state=42))]:
        m=make_pipeline(prep(),clf).fit(tr[f],tr[y])
        record(name,m.predict_proba(va[f])[:,1],m.predict_proba(te[f])[:,1])
    return pd.DataFrame(rows)
