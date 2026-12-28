"""New AI-assisted exploratory research code, not a paper replication."""
from math import ceil, floor, isfinite
from statistics import mean
from random import Random

POLICIES = ("last", "moving_mean", "seasonal_naive", "seasonal_drift", "empirical_quantile", "seasonal_residual_quantile")
SCENARIOS = ("stable", "seasonal", "level_shift", "intermittent", "rare_surge", "volatile")
def valid(x):
    x = list(x)
    if not x or any(not isinstance(v,(float,int)) or not isfinite(v) or v<0 for v in x):
        raise ValueError("nonempty finite non-negative observations required")
    return x
def quantile(xs, p):
    x = sorted(valid(xs))
    if not 0<=p<=1: raise ValueError("quantile probability out of range")
    return x[max(0,ceil(p*len(x))-1)]
def cost(order, demand, overage=1.0, underage=4.0):
    if min(order,demand,overage,underage)<0 or not all(isfinite(v) for v in (order,demand,overage,underage)):
        raise ValueError("cost inputs must be finite and nonnegative")
    return overage*max(0,order-demand)+underage*max(0,demand-order)
def decision(history, policy, period=12, overage=1., underage=4.):
    h=valid(history)
    if not isinstance(period,int) or period<1 or min(overage,underage)<0 or not isfinite(overage+underage) or overage+underage<=0:
        raise ValueError("invalid period or loss costs")
    p=underage/(underage+overage)
    if policy=="last": return h[-1]
    if policy=="moving_mean": return mean(h[-min(period,len(h)):])
    if policy=="seasonal_naive": return h[-period] if len(h)>=period else h[-1]
    if policy=="seasonal_drift":
        if len(h)<2*period: return decision(h,"seasonal_naive",period,overage,underage)
        change=mean(h[-period:])-mean(h[-2*period:-period])
        return max(0,h[-period]+change)
    if policy=="empirical_quantile": return quantile(h[-min(len(h),3*period):],p)
    if policy=="seasonal_residual_quantile":
        if len(h)<2*period: return decision(h,"empirical_quantile",period,overage,underage)
        residual=[h[i]-h[i-period] for i in range(period,len(h))][-3*period:]
        # Shift signed residuals to nonnegative support for reusable quantile.
        shift=min(residual)
        return max(0,h[-period]+shift+quantile([v-shift for v in residual],p))
    raise ValueError("unknown policy")
def rolling_test(values, train_size, period, overage=1., underage=4.):
    x=valid(values)
    if not 1<=train_size<len(x):raise ValueError("invalid train size")
    rows=[]
    for policy in POLICIES:
        orders=[decision(x[:i],policy,period,overage,underage) for i in range(train_size,len(x))]
        actual=x[train_size:]
        loss=[cost(q,d,overage,underage) for q,d in zip(orders,actual)]
        shortage=sum(max(0,d-q) for q,d in zip(orders,actual))
        rows.append(dict(policy=policy,periods=len(actual),mean_loss=mean(loss),mean_absolute_error=mean(abs(q-d) for q,d in zip(orders,actual)),fill_rate=1-shortage/sum(actual) if sum(actual) else 1,overage=mean(max(0,q-d) for q,d in zip(orders,actual))))
    return rows
def synthetic(scenario, seed, n=144):
    if scenario not in SCENARIOS:raise ValueError("unknown scenario")
    if n<60:raise ValueError("at least 60 periods")
    from math import sin,pi
    rng=Random(seed)
    values=[]
    for t in range(n):
        mu=100+0.15*t
        sd=10
        if scenario=="seasonal":mu+=25*sin(2*pi*t/12)
        if scenario=="level_shift" and t>=int(.75*n):mu+=40
        if scenario=="volatile":sd=10 if t<int(.75*n) else 35
        y=max(0,round(rng.gauss(mu,sd)))
        if scenario=="intermittent" and rng.random()<.35:y=0
        if scenario=="rare_surge" and rng.random()<.07:y*=2
        values.append(y)
    return values
def paired_bootstrap(differences, seed=20261227, n=2000):
    """Percentile interval across independent synthetic series only; not field data."""
    if not differences or n<100:raise ValueError("insufficient inputs")
    rng=Random(seed)
    m=len(differences)
    means=sorted(mean(rng.choices(differences,k=m)) for _ in range(n))
    return [means[floor(.025*(n-1))],means[ceil(.975*(n-1))]]
