// Contemporary AI-assisted test artifact. Not a reproduction of published research.
// Run from the demonstration directory: node robustness.mjs
import { inventory, governance } from './dist/engine.mjs';
import assert from 'node:assert/strict';

// Exact outcome enumeration: verify policy eligibility iff majority, provenance,
// distinct supporting groups and risk-dependent human oversight all hold.
const voteValues=['approve','reject','abstain'];
const groupValues=['A','B','C'];
const tuples=a=>a.flatMap(x=>a.flatMap(y=>a.map(z=>[x,y,z])));
const count={cases:0,majorityApproves:0,eligible:0,held:0,notEligible:0,correlatedMajority:0};
for(const votes of tuples(voteValues))for(const groups of tuples(groupValues))
for(const verified of [false,true])for(const highRisk of [false,true])for(const human of [false,true]){
  const result=governance({votes,groups,verified,highRisk,human});
  const supporters=votes.map((v,i)=>v==='approve'?groups[i]:null).filter(Boolean);
  const majority=supporters.length>=2;
  const distinct=new Set(supporters).size>=2;
  const eligible=majority&&distinct&&verified&&(!highRisk||human);
  assert.equal(result.status==='Eligible for simulated approval',eligible);
  assert.equal(result.status==='Not eligible',!majority);
  assert.equal(result.status==='Hold for review',majority&&!eligible);
  const reversed=governance({votes:[...votes].reverse(),groups:[...groups].reverse(),verified,highRisk,human});
  assert.equal(result.status,reversed.status);
  count.cases++;count.majorityApproves+=majority;count.eligible+=eligible;
  count.held+=majority&&!eligible;count.notEligible+=!majority;
  count.correlatedMajority+=majority&&!distinct;
}
// Deterministic empirical cases (not empirical field data). Evaluate fixed
// proposed orders on alternative synthetic out-of-model distributions.
const base={mean:100,spread:60,stock:30,capacity:150,purchase:2,holding:1,shortage:8};
const policy=inventory(base);
const n=10000;
const quant=(i)=> (i+.5)/n;
const clip=x=>Math.max(0,Math.round(x));
const tri=p=>p<.5? Math.sqrt(2*p)-1:1-Math.sqrt(2*(1-p));
const scenarios={
  matched:Array.from({length:n},(_,i)=>clip(100+60*tri(quant(i)))),
  high_demand:Array.from({length:n},(_,i)=>clip(125+60*tri(quant(i)))),
  low_demand:Array.from({length:n},(_,i)=>clip(65+60*tri(quant(i)))),
  wider_spread:Array.from({length:n},(_,i)=>clip(100+110*tri(quant(i)))),
  rare_surge:Array.from({length:n},(_,i)=>clip(i<9000?100+60*tri((i+.5)/9000):210+30*tri((i-9000+.5)/1000))),
  intermittent:Array.from({length:n},(_,i)=>i<3000?0:clip(100+60*tri((i-3000+.5)/7000)))
};
function evaluate(q,d){let excess=0,unmet=0,total=0;for(const v of d){excess+=Math.max(0,base.stock+q-v);unmet+=Math.max(0,v-base.stock-q);total+=v;}
return {order:q,expectedCost:q*base.purchase+(excess*base.holding+unmet*base.shortage)/d.length,fillRate:total?1-unmet/total:1};}
const results=[];
for(const [name,d] of Object.entries(scenarios)){
  let oracle=evaluate(0,d);for(let q=1;q<=base.capacity;q++){let x=evaluate(q,d);if(x.expectedCost<oracle.expectedCost-1e-9)oracle=x;}
  const mean=evaluate(policy.baseline.q,d), fixed=evaluate(policy.best.q,d);
  assert(oracle.expectedCost<=mean.expectedCost+1e-8);assert(oracle.expectedCost<=fixed.expectedCost+1e-8);
  results.push({name,meanBaseline:mean,fixedModel:fixed,oracleHindsight:oracle,modelVsBaselineCostDifference:fixed.expectedCost-mean.expectedCost,modelRegret:fixed.expectedCost-oracle.expectedCost});
}
console.log(JSON.stringify({artifact:"Exploratory AI-assisted synthetic robustness diagnostic, 2026-12-27",governance:count,inventory:{assumptions:base,scenarios:results},limitations:"Exhaustive finite rule verification, not security assurance. Demand distributions are fictional. Oracle is hindsight lower bound, not deployable. No evidence of research novelty or real field adoption."},null,2));
