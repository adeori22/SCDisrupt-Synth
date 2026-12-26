import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from researchkit.common import load,validate_group_split,expected_calibration_error,select_threshold,metrics
from researchkit.disruption import assemble,compare as disruption_compare
from researchkit.inventory import quantity,per_case_cost
from researchkit.ledger import audit,rewrite_example,compare as ledger_compare
from researchkit.governance import Review,blank_template,compare_reviewers
from researchkit.retail import ingest,score_external,synthetic_demand
ROOT=Path(__file__).resolve().parents[1]
class TestData(unittest.TestCase):
 def test_catalog_counts(self):
  import json,hashlib
  from researchkit.common import DATA
  entries=json.loads((DATA.parent/'catalog.json').read_text())
  self.assertEqual(len(entries),9)
  for e in entries:
   p=DATA/(e['dataset']+'.csv')
   self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),e['sha256'])
   self.assertEqual(len(pd.read_csv(p)),e['rows'])
 def test_windows(self):
  w=assemble(load('disruption_template_holdout'));self.assertEqual(len(w),600);self.assertEqual(len(w[w.split=='test']),90)
 def test_bad_group(self):
  with self.assertRaises(ValueError):validate_group_split(pd.DataFrame({'g':[1,1],'split':['train','test']}),'g')
 def test_bad_label(self):
  with self.assertRaises(ValueError):validate_group_split(pd.DataFrame({'g':[1,1],'split':['train','train'],'y':[0,1]}),'g','y')
 def test_no_exact_text_overlap(self):
  x=load('disruption_template_holdout');self.assertFalse(set(x[x.split=='train'].signal_text)&set(x[x.split=='test'].signal_text))
 def test_calibration(self):self.assertAlmostEqual(expected_calibration_error([0,1],[0,1]),0)
 def test_invalid_probabilities(self):
  with self.assertRaises(ValueError):expected_calibration_error([0],[-.1])
 def test_validation_threshold(self):self.assertGreaterEqual(select_threshold([0,0,1,1],[.1,.2,.7,.8]),.2)
 def test_metrics(self):self.assertEqual(metrics([0,1],[.1,.9],.5)['balanced_accuracy'],1)
class TestInventory(unittest.TestCase):
 def setUp(self):self.f=pd.DataFrame(dict(available_inventory=[2,2],order_capacity=[3,3],realized_period_demand=[5,1],purchase_cost_per_unit=[1,1],shortage_penalty_per_unit=[5,5],holding_penalty_per_unit=[2,2]))
 def test_feasible(self):np.testing.assert_array_equal(quantity(self.f,[99,0]),[3,0])
 def test_cost(self):np.testing.assert_array_equal(per_case_cost(self.f,[3,0])[0],[3,2])
 def test_shortage(self):np.testing.assert_array_equal(per_case_cost(self.f,[0,0])[1],[3,0])
 def test_invalid_action(self):
  with self.assertRaises(ValueError):per_case_cost(self.f,[4,0])
class TestLedger(unittest.TestCase):
 def setUp(self):
  d=load('blockchain_traceability_events');self.good=next(g for _,g in d[d.shipment_integrity_issue==0].groupby('shipment_id')).to_dict('records')
 def test_clean(self):self.assertTrue(audit(self.good)[0])
 def test_missing(self):self.assertFalse(audit(self.good[:-1])[0])
 def test_payload(self):
  d=[dict(x) for x in self.good];d[1]['lot_id']+='X';self.assertFalse(audit(d)[0])
 def test_full_rewrite_limit(self):self.assertTrue(audit(rewrite_example(self.good))[0])
 def test_test_shipments(self):
  d=ledger_compare();self.assertEqual(len(d),60);self.assertTrue((d.flag==d.label).all())
class TestGovernance(unittest.TestCase):
 def test_blank(self):self.assertEqual(blank_template(['S1'],'v0.5','R1').response_tier.iloc[0],'')
 def test_unknown_scenario(self):
  with self.assertRaises(ValueError):Review('Z','A','v0.5','B','r','reason','human','low').validate(['S'],'v0.5')
 def test_unknown_tier(self):
  with self.assertRaises(ValueError):Review('S','A','v0.5','X','r','reason','human','low').validate(['S'],'v0.5')
 def test_version_mismatch(self):
  with self.assertRaises(ValueError):Review('S','A','v1','B','r','reason','human','low').validate(['S'],'v0.5')
 def test_unknown_rule(self):
  with self.assertRaises(ValueError):Review('S','A','v0.5','A','r2','reason','human','low').validate(['S'],'v0.5',['r1'])
 def test_paired_agreement(self):
  def make(who,tiers):
   return pd.DataFrame([dict(scenario_id=f'S{i}',reviewer_id=who,specification_version='v0.5',response_tier=t,rule_ids='example',rationale='TEST ONLY',authority='example',uncertainty_note='test') for i,t in enumerate(tiers)])
  m=compare_reviewers(make('A',['A','B','D']),make('B',['A','C','D']),['S0','S1','S2'],'v0.5')
  self.assertAlmostEqual(m['exact_agreement'],2/3);self.assertEqual(m['disagreements'],['S1'])
class TestExternal(unittest.TestCase):
 def test_retail_import(self):
  p=ingest(ROOT/'fixtures/retail_synthetic_fixture.csv');self.assertNotIn('CustomerID',p);self.assertTrue(p.groupby('sku').date.apply(lambda x:x.is_monotonic_increasing).all());self.assertEqual(set(p.split),{'train','validation','test'})
 def test_no_future_features(self):
  p=ingest(ROOT/'fixtures/retail_synthetic_fixture.csv');s=p[p.sku==p.sku.iloc[0]];self.assertTrue(np.allclose(s.lag1.iloc[1:],s.observed_units.iloc[:-1]))
 def test_external_fixture_metrics(self):self.assertEqual(len(score_external(ingest(ROOT/'fixtures/retail_synthetic_fixture.csv'))),4)
 def test_synthetic_demand(self):self.assertEqual(len(synthetic_demand()),4)
if __name__=='__main__':unittest.main()
