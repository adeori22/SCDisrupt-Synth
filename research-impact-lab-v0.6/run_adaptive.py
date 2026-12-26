from pathlib import Path
from impactlab.mobility import ingest
from impactlab.adaptive import summarize
ROOT=Path(__file__).resolve().parent
r=summarize(ingest(ROOT/"data"/"uci-bike-day.csv"))
r.to_csv(ROOT/"results"/"adaptive_followup.csv",index=False,float_format="%.6f")
print(r.to_string(index=False))
