"""Run exploratory diagnostics; writes deterministic tables, not independent validation."""
from pathlib import Path
import json
import pandas as pd
from researchkit import disruption,inventory,ledger,retail,tabular
from researchkit.common import load
from researchkit.governance import blank_template
O=Path(__file__).resolve().parent/"results";O.mkdir(exist_ok=True)
def main():
 d,delta=disruption.compare();d.to_csv(O/"disruption_models.csv",index=False,float_format="%.6f");(O/"disruption_delta.json").write_text(json.dumps(delta,indent=2)+"\n")
 inv,ci=inventory.compare();inv.to_csv(O/"inventory_sensitivity.csv",index=False,float_format="%.6f");(O/"inventory_paired_bootstrap.json").write_text(json.dumps(ci,indent=2)+"\n")
 l=ledger.compare();l.to_csv(O/"traceability_test.csv",index=False)
 good=load("blockchain_traceability_events");g=next(g for _,g in good[good.shipment_integrity_issue==0].groupby("shipment_id"))
 rewrite=ledger.rewrite_example(g.to_dict("records"))
 (O/"ledger_limitations.json").write_text(json.dumps(dict(test_shipments=len(l),injected_faults=int(l.label.sum()),correct=int((l.flag==l.label).sum()),full_rewrite_passes_consistency_check=ledger.audit(rewrite)[0]),indent=2)+"\n")
 retail.synthetic_demand().to_csv(O/"demand_models.csv",index=False,float_format="%.6f")
 pd.concat([tabular.compare(k) for k in tabular.TASKS],ignore_index=True).to_csv(O/"tabular_models.csv",index=False,float_format="%.6f")
 g=load("governance_scenario_stimuli")
 blank_template(g.scenario_id,"COAIGF v0.5 (verify authorized version)","").to_csv(O/"governance_review_template.csv",index=False)
 print("Diagnostic tables generated. Review template unfilled; no real review results.")
if __name__=="__main__":main()
