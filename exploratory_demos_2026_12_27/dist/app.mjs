import {inventory,governance} from './engine.mjs';
const papers=[
['ICE / ITMC','AI as Trust Catalyst and Democratization Engine: Building Inclusive Governance for Mainstream Digital Ownership on Blockchain','10.1109/ICE/ITMC69012.2026.11814896'],
['EDUNINE','A Conceptual AI Framework for Personalized Learning in Engineering Education','10.1109/EDUNINE62390.2026.11547065'],
['SMC','The Governance Paradox: Adversarial Vulnerabilities of AI-Driven Authority in Blockchain Ecosystems','10.1109/SMC63593.2026.11788535'],
['TEMSCON LATAM','AI-Supported Governance in Blockchain-Based Digital Ownership Systems','10.1109/TEMSCONLATAM69899.2026.11778312'],
['TEMSCON LATAM','Agentic AI in Retail: Transforming Predictive and Prescriptive Analytics','10.1109/TEMSCONLATAM69899.2026.11778494']];
const $=id=>document.getElementById(id);
$('paperlist').innerHTML=papers.map(([venue,title,doi])=>`<article class="paper"><div class="venue">IEEE ${venue}<br>2026</div><div><h3>${title}</h3><p>DOI: ${doi}</p></div><a href="https://doi.org/${doi}" target="_blank" rel="noopener">Publisher record</a></article>`).join('');
const money=x=>x.toLocaleString('en-US',{style:'currency',currency:'USD'});
const metric=(label,val)=>`<div class="metric"><span>${label}</span><strong>${val}</strong></div>`;
const invForm=$('inv-form');let lastInv,lastGov;
function runInv(){const input=Object.fromEntries([...new FormData(invForm)].map(([k,v])=>[k,Number(v)]));const result=inventory(input);lastInv={prototype:'AI-assisted illustrative inventory model',input,result};const {baseline:b,best:o,savings}=result;
$('inv-summary').innerHTML=metric('Recommended order',o.q+' units')+metric('Expected cost reduction',money(savings));
const max=Math.max(1,b.cost,o.cost);
$('inv-chart').innerHTML=`<div class="chart" aria-label="Expected cost comparison">${[['Baseline',b.cost,''],['Optimized',o.cost,'best']].map(([name,c,cls])=>`<div class="bar-row"><span>${name}</span><div class="bar-track"><div class="bar ${cls}" style="width:${100*c/max}%"></div></div><strong>${money(c)}</strong></div>`).join('')}</div>`;
$('inv-table').innerHTML=`<table><thead><tr><th>Metric</th><th>Baseline</th><th>Optimized</th></tr></thead><tbody>${[['Order',b.q,o.q],['Expected unmet',b.unmet.toFixed(1),o.unmet.toFixed(1)],['Expected excess',b.excess.toFixed(1),o.excess.toFixed(1)],['Unit fill rate',(b.fill*100).toFixed(1)+'%',(o.fill*100).toFixed(1)+'%']].map(row=>`<tr>${row.map((v,i)=>i?'<td>'+v+'</td>':'<th scope="row">'+v+'</th>').join('')}</tr>`).join('')}</tbody></table>`;}
invForm.addEventListener('submit',e=>{e.preventDefault();runInv()});
$('inv-reset').onclick=()=>{invForm.reset();runInv()};
$('review-inputs').innerHTML=[0,1,2].map(i=>`<div class="review-row"><label>Agent ${i+1}<select name="vote${i}"><option value="approve">Approve</option><option value="reject">Reject</option><option value="abstain">Abstain</option></select></label><label>Evidence group<select name="group${i}"><option>A</option><option>B</option><option>C</option></select></label></div>`).join('');
const govForm=$('gov-form');
function runGov(){const f=govForm.elements,input={votes:[0,1,2].map(i=>f['vote'+i].value),groups:[0,1,2].map(i=>f['group'+i].value),verified:f.verified.checked,highRisk:f.highRisk.checked,human:f.human.checked};const result=governance(input);lastGov={prototype:'AI-assisted illustrative governance model',input,result};$('gov-summary').innerHTML=metric('Majority baseline',result.majority)+metric('Evidence-aware policy',result.status);$('gov-trail').innerHTML=result.trail.map(t=>`<li><span class="flag ${t.pass?'':'fail'}">${t.pass?'PASS':'NOT MET'}</span>${t.rule}</li>`).join('');}
function preset(name){const f=govForm.elements;[0,1,2].forEach(i=>{f['vote'+i].value=i===2?'reject':'approve';f['group'+i].value=i===1&&name!=='correlated'?'B':i===2?'C':'A'});f.verified.checked=name!=='unverified';f.highRisk.checked=true;f.human.checked=name==='authorized'||name==='unverified';if(name==='rejected')f.vote1.value='reject';runGov();}
$('preset').onchange=e=>preset(e.target.value);govForm.addEventListener('submit',e=>{e.preventDefault();runGov()});$('gov-reset').onclick=()=>{govForm.reset();preset('correlated')};
function download(name,data){const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
$('inv-export').onclick=()=>download('inventory-scenario.json',lastInv);$('gov-export').onclick=()=>download('governance-scenario.json',lastGov);
runInv();preset('correlated');
