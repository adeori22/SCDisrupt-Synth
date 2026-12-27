export function inventory(input) {
  const {mean, spread, stock, capacity, purchase, holding, shortage}=input;
  if (![mean,spread,stock,capacity,purchase,holding,shortage].every(Number.isFinite) || [mean,spread,stock,capacity,purchase,holding,shortage].some(x=>x<0) || !Number.isInteger(capacity) || capacity>2000 || !Number.isInteger(stock)) throw Error('Invalid scenario');
  // Fixed, equally weighted symmetric triangular quantiles: mean and half-width, not a fitted distribution.
  const demand=Array.from({length:201},(_,i)=>{const p=(i+.5)/201;const z=p<.5?Math.sqrt(2*p)-1:1-Math.sqrt(2*(1-p));return Math.max(0,Math.round(mean+spread*z));});
  const evaluate=q=>{
    let unmet=0,excess=0,total=0;
    for(const d of demand){unmet+=Math.max(0,d-stock-q);excess+=Math.max(0,stock+q-d);total+=d;}
    return {q,unmet:unmet/demand.length,excess:excess/demand.length,fill:total?1-unmet/total:1,cost:q*purchase+(unmet*shortage+excess*holding)/demand.length};
  };
  const baseline=evaluate(Math.max(0,Math.min(capacity,Math.round(mean-stock))));
  let best=evaluate(0);
  for(let q=1;q<=capacity;q++){const v=evaluate(q);if(v.cost<best.cost-1e-9)best=v;}
  return {baseline,best,savings:baseline.cost-best.cost,scenarioCount:demand.length};
}
export function governance({votes,verified,groups,highRisk,human}){
  if(!Array.isArray(votes)||votes.length!==3||votes.some(v=>!['approve','reject','abstain'].includes(v))||!Array.isArray(groups)||groups.length!==3||!groups.every(g=>['A','B','C'].includes(g)))throw Error('Invalid evidence');
  const majority=votes.filter(v=>v==='approve').length>=2;
  const supporting=new Set(groups.filter((_,i)=>votes[i]==='approve'));
  const trail=[
    {pass:majority,rule:'At least two recommendations support the action'},
    {pass:!!verified,rule:'Provenance marked verified in this scenario'},
    {pass:supporting.size>=2,rule:'Support from at least two distinct evidence groups'},
    {pass:!highRisk||!!human,rule:'High-risk action requires recorded human approval'}
  ];
  const status=!majority?'Not eligible':trail.every(t=>t.pass)?'Eligible for simulated approval':'Hold for review';
  return {majority:majority?'Approve':'Do not approve',status,distinctSupportingGroups:supporting.size,trail};
}
