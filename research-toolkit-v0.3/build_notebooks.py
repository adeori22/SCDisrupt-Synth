"""Build portable notebooks and optionally execute ordinary Python cells for recorded local output."""
import contextlib,io,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
N=ROOT/"notebooks";N.mkdir(exist_ok=True)
SETUP="""from pathlib import Path
import sys, os
root = Path.cwd()
if root.name == "notebooks":
    root = root.parent
if not (root / "researchkit").is_dir():
    raise RuntimeError("Run from toolkit root or notebooks directory")
sys.path.insert(0, str(root))
os.environ.setdefault("RESEARCH_DATA_DIR", str(root.parent / "research-benchmarks-v0.2" / "data"))
"""
items=[
("01_data_integrity","Dataset integrity and experimental units","Verify the original release hashes, split counts, missing-label status and no exact wording overlap. A row count is not an independent sample count.",[
'from researchkit.common import load,DATA\nimport json,hashlib,pandas as pd\nentries=json.loads((DATA.parent/"catalog.json").read_text())\nfor e in entries:\n    p=DATA/(e["dataset"]+".csv")\n    assert hashlib.sha256(p.read_bytes()).hexdigest()==e["sha256"]\n    print(e["dataset"],len(pd.read_csv(p)),e["group_key"])\nprint("Total rows:",sum(e["rows"] for e in entries))',
'from researchkit.disruption import assemble\nd=load("disruption_template_holdout")\nprint(assemble(d).groupby("split").y.agg(["size","sum"]))\nprint("Exact train-test text overlap:",len(set(d[d.split=="train"].signal_text)&set(d[d.split=="test"].signal_text)))']),
("02_disruption_source_fusion","Disruption early warning: source fusion and ablation","Compare text, numeric, combined and individual source models using grouped windows and validation-selected thresholds. Test results are exploratory; wording holds out templates, not all vocabulary.",[
'from researchkit.disruption import compare\nmodels,delta=compare()\nprint(models.round(4).to_string(index=False))',
'print("Paired average-precision difference, fusion minus numeric-only:",delta)\nprint("Interval reflects resampling of the observed 90 test windows; it is not confirmatory or real-world evidence.")']),
("03_inventory_decision","Operational decisions: constrained quantity and cost sensitivity","Compare policies under identical synthetic scenarios. Assess whether the advantage persists under changed shortage and holding costs. Models are kept fixed for sensitivity checks.",[
'from researchkit.inventory import compare\nmetrics,ci=compare()\nprint(metrics.round(4).to_string(index=False))',
'print("Paired supplier-group bootstrap reduction relative to tuned buffer:",ci)\nprint("Cost is in fictional units; holding and shortage trade-offs must be reported separately.")']),
("04_traceability_limitations","Hash-linked traceability: limits and counterexamples","A chain consistency test detects sparse injected faults but does not authenticate a shipment. A full-chain rewrite with recomputed digests illustrates why a trusted external anchor is required.",[
'from researchkit.ledger import compare, audit, rewrite_example\nfrom researchkit.common import load\nd=compare(); print(d.groupby("fault_type")[["label","flag"]].agg(["size","sum"]))\nprint("Correct:",sum(d.flag==d.label),"of",len(d))',
'x=load("blockchain_traceability_events")\ng=next(g for _,g in x[x.shipment_integrity_issue==0].groupby("shipment_id"))\nprint("Initial:",audit(g.to_dict("records")))\nprint("Full rewrite:",audit(rewrite_example(g.to_dict("records"))))\nprint("This is a toy consistency limitation, not real security evaluation.")']),
("05_governance_review_protocol","Governance review: independent rating workflow","The public package does not contain the frozen normative rules. Import/verify an authorized rulebook privately. This notebook creates an unfilled rating sheet; it deliberately does not generate evaluator answers.",[
'from researchkit.governance import blank_template\nfrom researchkit.common import load\nx=load("governance_scenario_stimuli")\nassert x.reviewer_response_tier.isna().all()\nr=blank_template(x.scenario_id,"COAIGF v0.5 (verify authorized version)","")\nprint(r.head(3).to_string(index=False))\nprint(len(r),"unadjudicated scenarios; no actual reviews.")',
'print("Next: two or more consenting qualified evaluators, authorized rule IDs, blinded rationale and prereviewed evaluation protocol. Use compare_reviewers only on real submitted ratings.")']),
("06_retail_forecasting","Retail demand: naive baselines and external importer","Synthetic demand is compared against simple lag/mean methods. For real-data use, obtain the licensed UCI Online Retail XLSX yourself. The provided fixture is synthetic only, not observed demand.",[
'from researchkit.retail import synthetic_demand,ingest,score_external\nprint(synthetic_demand().round(4).to_string(index=False))',
'fixture=root/"fixtures"/"retail_synthetic_fixture.csv"\npanel=ingest(fixture)\nprint("Synthetic fixture rows:",len(panel))\nprint(score_external(panel).round(4).to_string(index=False))\nprint("Fixture test only: real-world results not available.")']),
("07_operations_and_review","Operational SLA, delivery risk and review integrity","Compare a simple logistic baseline and gradient boosting on fixed synthetic splits; check Brier score and calibration error alongside ranking. Review suspicion labels do not establish fraud.",[
'from researchkit.tabular import TASKS,compare\nimport pandas as pd\nprint(pd.concat([compare(t) for t in TASKS]).round(4).to_string(index=False))'])
]
def cell(kind,content,index):
 v=dict(cell_type=kind,metadata={},id=f"cell-{index:03}",source=content.splitlines(keepends=True))
 if kind=="code":v.update(execution_count=None,outputs=[])
 return v
def build(execute=False):
 for slug,title,desc,codes in items:
  cells=[cell("markdown",f"# {title}\n\n{desc}\n\n**Status:** AI-assisted exploratory research, not a replication of previously published results.",0),cell("code",SETUP,1)]
  cells.extend(cell("code",x,i+2) for i,x in enumerate(codes))
  if execute:
   ctx={"__name__":"__main__"}
   n=0
   for c in cells:
    if c["cell_type"]!="code":continue
    n+=1;out=io.StringIO()
    with contextlib.redirect_stdout(out):exec(compile("".join(c["source"]),slug,"exec"),ctx)
    c["execution_count"]=n
    c["outputs"]=[dict(output_type="stream",name="stdout",text=out.getvalue().splitlines(keepends=True))] if out.getvalue() else []
  nb=dict(nbformat=4,nbformat_minor=5,metadata=dict(kernelspec=dict(display_name="Python 3",language="python",name="python3"),language_info=dict(name="python",version="3.12"),execution_note="Code cells executed locally as ordinary Python, not via Jupyter kernel." if execute else "Unexecuted"),cells=cells)
  (N/(slug+".ipynb")).write_text(json.dumps(nb,indent=2)+"\n")
  print("PASS" if execute else "WRITTEN",slug)
if __name__=="__main__":build("--execute" in sys.argv)
