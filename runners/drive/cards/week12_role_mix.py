"""Equal reporting opportunities with fine and broad role codes."""
from pathlib import Path
from itertools import combinations
import numpy as np
from . import week12 as w, week12_within as paired, week12_diary as di, week12_fits as fits
from .week11_r44_common import check, result, summary

PARENT = w.PREFIX+'EXPO-extra-roles'


def design(u):
    if w.name(u) != 'EXPO-extra-mix':
        raise ValueError(u)
    plan = paired.design(PARENT)
    return w.plan(plan['source'],plan['expected'],[*plan['requires'],PARENT],240,3,
                  [Path(paired.__file__),w.SHEET.with_name('ROLE_MIX_2026-12-18.md')])


def diversity(counts):
    n = sum(counts)
    if len(counts)!=11 or min(counts)<0 or n<10:
        raise ValueError('Unsupported role roster')
    broad = [sum(counts[:4]),counts[4],counts[5],sum(counts[6:10]),counts[10]]
    def different(v):
        return 100*(1-sum(c*(c-1) for c in v)/(n*(n-1)))
    return [paired.rare(counts),paired.rare(broad),different(counts),different(broad)]


def fixture():
    assert diversity([10]+[0]*10)==[1,1,0,0]
    fine,broad,d,db = diversity([5,5]+[0]*9)
    assert fine==2 and broad==1 and np.isclose(d,100*25/45) and db==0
    pop = [1]*4+[3]*4+[5]*4
    q = diversity([4,0,4,0,4]+[0]*6)
    for j,roles in enumerate((pop,[1]*8+[5]*4)):
        assert np.isclose(q[j],np.mean([len(set(t)) for t in combinations(roles,10)]))
        assert np.isclose(q[2+j],100*np.mean([a!=b for a,b in combinations(roles,2)]))
    return dict(constant=True,work_collapses=True,exact_two_and_ten=True)


def run(u,d,mode):
    f = di.di.sequence('0057',[di.ROLE,di.CRIT])
    f['id'] = f.id.astype(str)
    roster = di.measures(f,di.trait.scores('0057')).dropna(subset=list(fits.TRAITS))
    mask, _, controls = fits.layout(roster,'e3')
    g = roster.loc[mask]
    t = f.loc[f.interaction.eq(1)&f[di.ROLE].notna()]
    counts = t.groupby(['id',di.ROLE]).size().unstack(fill_value=0)
    if not set(counts.columns).issubset(range(1,12)):
        raise ValueError('Unknown role')
    counts = counts.reindex(index=g.index,columns=range(1,12),fill_value=0)
    good = counts.sum(axis=1).ge(10).to_numpy()
    x = g.Extraversion.to_numpy(float)[good]
    C = controls[good]
    v = counts.loc[good].to_numpy(int).tolist()
    parent = result(PARENT)['quantities'][1]
    old = np.array([paired.rare(r) for r in v])
    beta = fits.slopes(x,old,C)*old.std()
    if parent['n']!=len(x) or not np.isclose(parent['val'],beta,rtol=0,atol=1e-10):
        raise ValueError('Parent slope or roster mismatch')
    metrics = np.array([diversity(r) for r in v])
    if not np.all(metrics[:,[1,3]]<=metrics[:,[0,2]]+1e-12):
        raise ValueError('Grouping increased diversity')
    q = []
    for j,label in enumerate(['Expected roles in ten reports','Two different categories, percentage points']):
        a = np.column_stack([x,C,metrics[:,2*j:2*j+2]])
        estimates,intervals = paired.paired(a,paired.exposure_coef,[451218,44])
        for k,name in enumerate(['Eleven categories','Five groups','Grouped minus original']):
            q.append(dict(label=label+' / '+name,val=estimates[k],iv=intervals[k],n=len(x),unit='people'))
    summary(d,u,decision='description',quantities=q,
            seen='Exploratory. The slope for role variety was smaller at ten reports than across all reports. The grouping was chosen after that comparison.',
            source='OpenESM 0057 Wave 1. First recorded role in each interaction. See the [role codes](W11-AQ10-bind.md).',
            sample='The same people and eligible reports as in the [ten-report comparison](W12-EXPO-extra-roles.md).',
            method='Combine roles 1–4 as work and 7–10 as family. Keep friend or acquaintance, partner and other separate. Draw without replacement. Estimate slopes per standard deviation of Extraversion holding log answers and log interactions fixed. Intervals resample people together 2,000 times.',
            basis='The first comparison counts expected categories in ten reports. The second is the probability that two reports from one respondent name different categories. The last line of each comparison measures the change from grouping.',
            limit='The categories reflect the questionnaire. The reports cannot distinguish the number of individuals encountered or the effect of deciding when to answer.')
