"""AQ10. Registered paired forward and backward company fits.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: The scalar null should give concordant signs. The
alternative has lonely positive, ashamed negative. The direction of failure is as follows.
unpleasantness, two-sided shuffles and backward fits prevent a positive
interpretation of a same-sign, noisy or temporally symmetric result.
Verdict bands per arm, exhaustive: apply the calibration and pleasure checks, then
simple signs, time symmetry and shuffle count. On any failed gate withhold
the finding. No word on descriptive variants.
"""
import numpy as np
import pandas as pd
from . import week11_ij as ij,week11_ij_count as ct,week11_ij_m2 as m,week11_ih_diary as di,week11_lat2_controls as ctl
from .week11_r44_common import op,check

def design(unit):
    k=ij.key(unit)
    if not ij.cells('AQ10-count')['opens']:raise ValueError('Count gate')
    needs=['AQ10-bind','AQ10-count']
    if k=='AQ10-company-0057':needs+=['AQ10-cal-company','AQ10-company-check']
    elif k!='AQ10-company-check':needs+=['AQ10-company-0057']
    return ij.design_for(unit,'OpenESM consecutive answered prompts, Wave 1',di.pins(k.endswith('0056')),
                        needs,[di,ct,m,ctl],peak=2.4)

def fifth(x):
    return np.ceil(x.groupby('id').int_pleasure.rank(method='average',pct=True)*5).clip(1,5)

def reading(z,cal,pleasure):
    if cal['failed_cells']:return 'could not say','Unresolved false alarms in '+', '.join(cal['failed_cells'])
    if any(m.sign(pleasure[k]['slope'])!=-1 for k in m.FEEL):
        return 'could not say','The two negative pleasure slopes were not both established.'
    word=m.word([z[k] for k in m.FEEL])
    if word=='could not say':return word,'More than ten shuffled figures reached the observed magnitude.'
    return word,'The simple forward intervals decide the signs. Time symmetry takes priority over a directional crossing.'

def fixture():
    x=pd.DataFrame(dict(id=[1]*5+[2],int_pleasure=[1,1,3,4,5,1]))
    assert fifth(x).tolist()==[2,2,3,4,5,5]
    neg=dict(hi=-.1,lo=-.3)
    pos=dict(lo=.1,hi=.3)
    z={ct.L:dict(forward=pos,backward=neg),ct.S:dict(forward=neg,backward=pos)}
    p={k:{'slope':neg} for k in m.FEEL}
    assert reading(z,{'failed_cells':[]},p)[0]=='regulates'
    assert reading(z,{'failed_cells':['skips']},p)[0]=='could not say'
    p[ct.S]={'slope':dict(lo=-1,hi=0)}
    assert reading(z,{'failed_cells':[]},p)[0]=='could not say'
    return dict(pleasure_boundary=True,ties=True,calibration_priority=True,whole_people=ctl.fixture())

def simple(operator,x,feelings,shuffle=0,person=False,forms=False):
    band=ct.pool(x.slot)
    held=m.held(band.to_numpy(),x.type_interaction.fillna(0).to_numpy(),x.partner.fillna(0).to_numpy())
    if forms:
        # For no-interaction rows set the interaction-only indicators to reference.
        # The added form flag accounts for the difference of forms.
        group=x.company.eq(1)
        h=m.held(band[group].to_numpy(),x.loc[group,'type_interaction'].to_numpy(),x.loc[group,'partner'].to_numpy())
        hc=m.indicators(band[group].to_numpy())
        cov=np.zeros((len(x),h.shape[1]-hc.shape[1]))
        cov[group,:]=h[:,hc.shape[1]:]
        held=np.column_stack((m.indicators(band.to_numpy()),cov,x.company)) if group.any() else m.indicators(band.to_numpy())
    out={}
    for k in feelings:
        v=x.dropna(subset=[k])
        h=held[x[k].notna()]
        out[k]=m.fit(operator,v[k].to_numpy(),v.before.to_numpy(),v['next'].to_numpy(),h,
                     (v.id if person else v.dayid).to_numpy(),v.id.to_numpy(),shuffle)
    return out

def run(unit,d,mode):
    tag=ij.key(unit)
    k='0056' if tag.endswith('0056') else '0057'
    operator=op('pairs')
    feelings=[ct.S] if k=='0056' else m.FEEL
    cols=list(feelings)
    if tag.endswith('all'):cols+=['occup_lonely','occup_ashamed']
    if tag.endswith('table'):cols+=di.aq2.FEELINGS+['int_pleasure']
    if tag.endswith('check'):cols+=['int_pleasure']
    if tag in ['AQ10-help','AQ10-same']:cols+=['int_angry','beh_help']
    f=ct.source(k,cols)
    if tag=='AQ10-help':
        f['help_next']=f.loc[f.interaction.eq(1)].groupby(['id','day']).beh_help.shift(-1)
    x=ct.frame(f,feelings,tag.endswith('all'))
    if k=='0057' and not tag.endswith('all'):
        if any(ij.cells('AQ10-count')[name]!=v for name,v in ct.counts(x).items()):raise ValueError('Changed triples')
    word='description'
    note=''
    if tag.endswith('check'):
        y=fifth(x)
        z={}
        for key in feelings:
            fit=operator.run(y,x[key],x.id,x_names=['feeling'],linear=True)
            if fit['void']:raise ValueError(fit['reason'])
            z[key]=dict(slope=fit['coef']['feeling'],counts=fit['counts'],
                        means={c:{str(v):dict(mean=g[key].mean(),rows=len(g),people=g.id.nunique())
                               for v,g in x.groupby(c)} for c in ['type_interaction','partner']})
    elif tag.endswith('0057'):
        z=simple(operator,x,feelings,200)
        word,note=reading(z,ij.cells('AQ10-cal-company'),ij.cells('AQ10-company-check'))
    elif tag.endswith('all'):
        z={'both':simple(operator,x,feelings,forms=True),
           'interaction':simple(operator,x[x.company.eq(1)],feelings),
           'no_interaction':simple(operator,x[x.company.eq(0)],feelings)}
    elif tag.endswith('halves'):
        half=ctl.halves(x.id.astype(str))
        z={str(i):simple(operator,x[half.eq(i)],feelings) for i in [0,1]}
    elif tag in ['AQ10-same','AQ10-help']:
        if tag.endswith('same'):
            x=x[x['next'].eq(1)].dropna(subset=['partner','next_partner']).copy()
            y=x.next_partner.eq(x.partner).astype(int)
        else:
            x=x.dropna(subset=['help_next'])
            y=x.help_next
        h=m.held(ct.pool(x.slot),x.type_interaction,x.partner)
        z={}
        for key in ['int_angry',ct.S]:
            fit=operator.run(y,np.column_stack((x[key],h)),x.dayid,cluster=x.id,linear=False,
                             x_names=['feeling']+['hold'+str(i) for i in range(h.shape[1])])
            z[key]=dict(counts=fit['counts'],slope=fit['coef'].get('feeling'),reason=fit['reason'])
    else:
        if tag.endswith('table'):
            x['pleasure_fifth']=fifth(x)
            feelings=[v for v in di.aq2.FEELINGS if v not in feelings]+['pleasure_fifth']
        if tag.endswith('near'):x=x[x.near]
        z=simple(operator,x,feelings,person=tag.endswith('person'))
        if tag.endswith(('table','person')):z={k:{'forward':v['forward']} for k,v in z.items()}
    ij.finish(d,unit,z,word,rows=len(x),people=x.id.nunique(),note=note)
