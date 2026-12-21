"""Produce the county panel, spatial diagnostics, and transparent screening scenarios."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse, stats
from scipy.special import ndtr

D = Path(__file__).resolve().parents[1] / 'site/atlas/data'
SEED = 202412
PERMS = 999


def pct(num, den):
    return 100 * num / den.where(den > 0)


def margin(df):
    # ACS subset proportion approximation, falling back to ratio if negative.
    squared = df.bb_moe**2
    adjustment = (df.rate * df.hh_moe / 100)**2
    variance = (squared - adjustment).where(squared >= adjustment, squared + adjustment)
    return pct(np.sqrt(variance), df.households)


def spatial(frame, edges):
    index = pd.Index(frame.fips)
    i, j = index.get_indexer(edges.a), index.get_indexer(edges.b)
    assert min(i.min(), j.min()) >= 0 and (i != j).all()
    n = len(index)
    adj = sparse.csr_matrix((np.ones(len(i)), (i,j)), shape=(n,n))
    adj = adj + adj.T
    assert adj.max() == 1
    values = frame.rate.to_numpy()
    use = np.isfinite(values)
    adj = adj[use][:,use]
    y = values[use]
    degree = np.asarray(adj.sum(axis=1)).ravel()
    keep = degree > 0
    w = sparse.diags(1 / degree[keep]) @ adj[keep][:,keep]
    z = y[keep] - y[keep].mean()
    def moran(v):
        return float(v @ (w @ v) / (v @ v))
    observed = moran(z)
    rng = np.random.default_rng(SEED)
    exceed = sum(moran(rng.permutation(z)) >= observed for _ in range(PERMS))
    # Gi* uses binary, self-inclusive weights on the same non-island graph.
    k = degree[keep] + 1
    gi = (adj[keep][:,keep] @ z + z) / (z.std() * np.sqrt(k*(len(z)-k)/(len(z)-1)))
    q = stats.false_discovery_control(2 * ndtr(-np.abs(gi)), method='bh')
    frame['cluster'] = 'Untested'
    positions = frame.index[use][keep]
    frame.loc[positions,'gi_z'] = gi
    frame.loc[positions,'q_value'] = q
    frame.loc[positions,'cluster'] = np.where(q > .05, 'No signal', np.where(gi>0,'High','Low'))
    return dict(moran=round(observed,4), p=(1+exceed)/(1+PERMS), n=len(z),
                excluded=n-len(z), classes=frame.cluster.value_counts().to_dict())


def regression(df):
    import statsmodels.formula.api as smf
    vars = ['log_income','poverty','college','rural_share']
    sub = df.assign(log_income=np.log2(df.income.where(df.income>0))).dropna(subset=['rate']+vars)
    model = smf.ols('rate ~ log_income + poverty + college + rural_share + C(state)',data=sub)
    fit = model.fit(cov_type='cluster',cov_kwds={'groups':sub.state},use_t=True)
    ci = fit.conf_int()
    return dict(n=len(sub),states=int(sub.state.nunique()),adjusted_r2=round(fit.rsquared_adj,4),
                estimates={v:[round(float(x),4) for x in (fit.params[v],*ci.loc[v])] for v in vars})


def build():
    panel = pd.read_csv(D/'survey.csv', dtype={'fips':str})
    ctx = pd.read_csv(D/'context.csv', dtype={'fips':str})
    assert not panel.duplicated(['year','fips']).any()
    assert panel.groupby('year').size().eq(len(ctx)).all()
    assert panel.fips.str.fullmatch(r'\d{5}').all()
    assert (panel.subscribers.dropna() >= 0).all()
    assert not (panel.subscribers > panel.households).any()
    panel['rate'] = pct(panel.subscribers, panel.households)
    panel['moe'] = margin(panel)
    panel['gap'] = panel.households - panel.subscribers
    panel['offline_pct'] = pct(panel.no_internet,panel.households)
    panel['cell_pct'] = pct(panel.cell_only,panel.households)
    panel = panel.sort_values(['fips','year'])
    panel['change'] = panel.rate - panel.groupby('fips').rate.transform(lambda x:x.iloc[0])
    panel = panel.merge(ctx[['fips','state','county']],on='fips',validate='many_to_one')
    panel.round(5).to_csv(D/'panel.csv',index=False)
    now = panel[panel.year==panel.year.max()].merge(ctx,on=['fips','state','county'],validate='one_to_one')
    now['poverty'] = pct(now.poor,now.poverty_base)
    now['college'] = pct(now.ba+now.ma+now.professional+now.phd,now.adults)
    now['device_gap'] = pct(now.no_computer,now.device_base)
    now['low_base'] = now.hh_under10 + now.hh_10_20
    now['low_bb'] = now.bb_under10 + now.bb_10_20
    now['low_income_rate'] = pct(now.low_bb,now.low_base)
    now['group'] = np.select([now.rural_share.isna(),now.rural_share>=50],
                             ['Unclassified','Majority rural'],default='Majority urban')
    # Use average tied ranks. Higher means higher screening priority.
    need = (100-now.rate).rank(pct=True)
    scale = now.gap.rank(pct=True)
    now['priority'] = 100*(.5*need+.5*scale)
    now['equity'] = 100*(.8*need+.2*scale)
    now['reach'] = 100*(.2*need+.8*scale)
    now['reliable_screen'] = (now.moe<=5) & now.rate.notna()
    def top(col):
        return now[now.reliable_screen].nlargest(50,col)
    summary = {'spatial':spatial(now,pd.read_csv(D/'neighbors.csv',dtype=str)),
               'regression':regression(now), 'years':{}, 'groups':{}, 'scenarios':{}}
    for attr, col, data in [('years','year',panel),('groups','group',now)]:
        for label, rows in data.groupby(col):
            valid = rows.dropna(subset=['rate'])
            summary[attr][str(label)] = dict(counties=len(valid), households=int(valid.households.sum()),
                gap=int(valid.gap.sum()), rate=round(100*valid.subscribers.sum()/valid.households.sum(),3))
    for col in ['priority','equity','reach']:
        subset = top(col)
        summary['scenarios'][col] = dict(gap=int(subset.gap.sum()), rural=int((subset.group=='Majority rural').sum()),
            overlap=len(set(top('priority').fips)&set(subset.fips)), examples=subset.fips.head(5).tolist())
    summary['screened_out'] = int((~now.reliable_screen).sum())
    valid = now.dropna(subset=['low_bb','low_base'])
    summary['under20k'] = round(100*valid.low_bb.sum()/valid.low_base.sum(),3)
    summary['over20k'] = round(100*(valid.subscribers-valid.low_bb).sum()/(valid.households-valid.low_base).sum(),3)
    now.round(6).to_csv(D/'counties.csv',index=False)
    (D/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    print('RESULTS',json.dumps(summary))
    print(top('priority')[['fips','state','county','rate','moe','gap']].head(8))


if __name__ == '__main__':
    build()
