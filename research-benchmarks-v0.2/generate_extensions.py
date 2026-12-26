"""New AI-assisted synthetic research drafts; independent of proprietary data."""
from pathlib import Path
import csv, random, math, datetime, collections
ROOT=Path(__file__).resolve().parent; D=ROOT/'data'
D.mkdir(exist_ok=True)
def save(name,rows):
    with (D/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(name,len(rows))
def split(i,n): return 'train' if i<n*.7 else 'validation' if i<n*.85 else 'test'
def logistic(x): return 1/(1+math.exp(-x))
def date(i): return (datetime.date(2025,1,1)+datetime.timedelta(days=i)).isoformat()
def disruption():
    rng=random.Random(2026122701); rows=[]
    templates={
      'train':['The {actor} notes {signal} for {sector}.','An update from {actor} reports {signal} affecting {sector}.','The latest {actor} brief describes {signal} in {sector}.'],
      'validation':['For {sector}, a {actor} bulletin describes {signal}.','According to a {actor} note, {sector} faces {signal}.'],
      'test':['In the {sector} market, {actor} observed {signal}.','The {sector} outlook features {signal}, per {actor}.']}
    signals=[['steady freight bookings','routine order cycles','stable staffing'],['volatile lead times','sporadic order changes','short-term staffing gaps'],['persistent booking constraints','sharp order volatility','repeated staffing shortages']]
    for i in range(600):
        s=split(i,600); risk=rng.randrange(3); congestion=rng.random(); buffer=rng.randrange(2,31)
        label=int(rng.random()<logistic(-2.2+1.1*risk+1.3*congestion-.04*buffer))
        sector=rng.choice(['electronics','food','industrial parts','retail'])
        for j,actor in enumerate(['news','supplier','social media','financial report']):
            # Risk cue is noisy and observed before the synthetic outcome. No target-conditioned text.
            cue=max(0,min(2,risk+rng.choices([-1,0,1],[.25,.5,.25])[0]))
            t=rng.choice(templates[s])
            rows.append(dict(record_id=f'CH-{i:04}-{j}',window_id=f'CH-{i:04}',source_type=actor,observation_date=date(i//4),sector=sector,signal_text=t.format(actor=actor,signal=rng.choice(signals[cue]),sector=sector),congestion_index=round(congestion,3),inventory_buffer_days=buffer,disruption_next_7d=label,split=s))
    assert len(rows)==2400
    save('disruption_template_holdout.csv',rows)
def demand():
    rng=random.Random(2026122702); rows=[]
    for sku in range(60):
        base=rng.uniform(.15,3); price=rng.uniform(10,90); hist=[]
        # independent draw from a zero-inflated count process with day effects, promotions and price.
        for day in range(121):
            promo=int(rng.random()<.12); wd=day%7
            lam=base*(1.6 if promo else 1)*(1.25 if wd>=5 else 1)
            units=0 if rng.random()<.45 else max(0,round(rng.gauss(lam, max(.5,lam*.6))))
            hist.append((units,promo,wd))
        for day in range(7,120):
            past=[h[0] for h in hist[day-7:day]]
            rows.append(dict(sku_id=f'SKU-{sku:03}',forecast_date=date(day),unit_price=round(price,2),target_weekday=hist[day][2],planned_promotion=hist[day][1],lag_1=hist[day-1][0],lag_7=hist[day-7][0],mean_last_7=round(sum(past)/7,3),zero_days_last_7=past.count(0),units_sold_target=hist[day][0],split=split(day,120)))
    save('intermittent_retail_demand.csv',rows)
def reviews():
    rng=random.Random(2026122703); rows=[]
    texts=['My stay was pleasant, with normal service.','The room was fine but the check-in was slow.','A good location; breakfast was average.','Service was consistent with the listing.','The location worked well for our trip.','The description broadly matched my experience.']
    for i in range(1200):
        burst=rng.randint(1,25); verified=rng.randrange(2); account_age=rng.randint(1,1000); similarity=round(rng.random(),3); prior=rng.randint(0,40)
        prob=logistic(-1.7+.09*burst-1.0*verified-.0015*account_age+2.0*similarity-.02*prior)
        rows.append(dict(review_id=f'REV-{i:05}',arrival_date=date(i//10),review_text=rng.choice(texts),verified_booking=verified,account_age_days=account_age,prior_review_count=prior,reviews_last_hour=burst,text_similarity_index=similarity,synthetic_suspicious_review=int(rng.random()<prob),split=split(i//10,120)))
    save('review_integrity_signals.csv',rows)
def governance():
    rng=random.Random(2026122704); rows=[]
    for i in range(192):
        rows.append(dict(scenario_id=f'GOV-{i:04}',asset_context=rng.choice(['marketplace','custodian','DAO','protocol']),event_type=rng.choice(['suspected manipulation','provenance inconsistency','detector disagreement','policy dispute']),event_consequence=rng.choice(['low','moderate','high']),evidence_quality=rng.choice(['insufficient','limited','substantial','strong']),model_uncertainty=rng.choice(['high','moderate','low']),reversibility=rng.choice(['reversible','partially reversible','irreversible']),scope=rng.choice(['asset','wallet cluster','marketplace','protocol']),jurisdiction_status=rng.choice(['uncertain','identified','conflict']),adversarial_suspicion=rng.choice(['none','elevated','high']),policy_authority_confirmed=rng.choice(['yes','no','unclear']),reviewer_response_tier='',reviewer_rationale='',adjudication_status='unadjudicated'))
    save('governance_scenario_stimuli.csv',rows)
if __name__=='__main__':
    disruption(); demand(); reviews(); governance()
