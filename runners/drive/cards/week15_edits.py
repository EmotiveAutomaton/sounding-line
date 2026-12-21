"""Owner restorations by editing history.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a mere change is not a restore.
Under the alternative an exact return to the old text increases the count.
The failure direction of including an earlier restore is an upward bias.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

def inputs(u):
    return {**b.inputs(b.C),Path(b.__file__):None,DESIGN/'EDITS.md':None}

def later(g,i):
    r=g[i]
    return any(z['editor']==r['editor'] and z['time']>r['time'] and z['after']==r['before'] for z in g[i+1:])

def fixture(u):
    require(len({s['site'] for s,_ in b.edit.sources()})==5,'Site labels')
    g=[dict(editor=1,time=i,before=a,after=z) for i,(a,z) in enumerate([('a','b'),('b','c'),('c','a')])]
    require(later(g,0) and not later(g,1),'Restore rule')
    g[2]['editor']=2
    require(not later(g,0),'Cross owner')
    require(np.allclose(weights([(0,0),(0,0),(0,1),(1,0)]),[.5,.5,1,0]),'Bad overlap')
    return dict(restore=True,cross_owner=False,weights=True)

def weights(keys):
    n=Counter(keys)
    return np.array([min(1.,n[s,1-g]/n[s,g]) for s,g in keys])

def collect(revert):
    for site,path in b.edit.sources():
        for group in b.histories(path,Counter()):
            for i,z in enumerate(group):
                g=b.regime(group,i)
                if g is None or (revert and not g):continue
                prev=group[i-1]
                t=(z['time']-prev['time']).total_seconds()/60
                owner=(site['site'],z['editor'])
                if revert:
                    surface=b.edit.surface(prev['before'])==b.edit.surface(prev['after'])
                    yield owner,t,(surface,prev['reason']!='other'),z['after']==prev['before']
                else:
                    yield owner,t,g,later(group,i),b.band(z)

def reverts():
    cuts=defaultdict(list)
    for who,t,g,flag in collect(True):
        cuts[g].append((who,t,flag))
        cuts['pooled'].append((who,t,flag))
    rows=[]
    require(sum(y for _,_,y in cuts['pooled'])==84,'Revert census')
    for key,cell in cuts.items():
        tag='All' if key=='pooled' else f'Surface {int(key[0])} coded reason {int(key[1])}'
        n=len(set(z[0] for z in cell))
        if n<11:continue
        rows.extend([[tag+' prompted',len(cell),'edits'],[tag+' owners',n,'site editors'],
            [tag+' exact',float(np.mean([y for _,_,y in cell])),'share']])
        for p,x in zip([25,50,75],np.percentile([t for _,t,_ in cell],[25,50,75])):
            rows.append([tag+f' p{p}',float(x),'minutes'])
    return report('How often does the owner restore the exact text before another editor intervened?',b.SITES,
        'Owner revisions within 30 days of another editor on that post. Group by unchanged lower-case alphanumerics and a classified reason on the preceding revision. Quartiles refer to all response times in that cell.',
        rows,'An uncategorized reason and a missing one both enter the other category. An exact restore cannot establish motive.')

def cooling(scale=1):
    data=list(collect(False))
    edges=np.array([30,120,720,1440,4320])*scale
    keys=[((o[0],*s),g) for o,t,g,y,s in data]
    wt=weights(keys)
    cells=defaultdict(lambda:defaultdict(lambda:np.zeros(2)))
    for (o,t,g,y,s),v in zip(data,wt):
        j=int(np.searchsorted(edges,t))
        for site in (str(o[0]),'Pooled'):
            for kind,h in [('raw',1.),('matched',v)]:
                if h:
                    a=cells[site,kind,g,j][o]
                    a[0]+=h*y
                    a[1]+=h
    rows=[]; ci={}
    for (site,kind,g,j),owners in sorted(cells.items()):
        n=len(owners)
        if n<11:continue
        a=np.array(list(owners.values()))
        mode=['routine','prompted'][g]
        label=f'{site} {kind} {mode} band {j+1}'
        rate=float(a[:,0].sum()/a[:,1].sum())
        gen=rng('cool',label)
        boot=[]
        for _ in range(40):
            draws=a[gen.integers(n,size=(50,n))].sum(axis=1)
            boot.extend(draws[:,0]/draws[:,1])
        rows.extend([[label+' owners',n,'site editors'],[label+' support',float(a[:,1].sum()),'effective edits'],[label,rate,'share']])
        ci[label]=np.quantile(boot,[.025,.975]).tolist()
    require(rows,'No eligible cell')
    return report('How often is an owner edit later reversed by that owner, by time since the preceding edit?',b.SITES,
        'Bands start at the observed positive gap and end at '+', '.join(str(int(v)) for v in edges)+
        ' minutes, then longer. A later owner edit must restore this edit’s exact before text. Compare raw shares and equal regime mass within site, quarter and log2 length bands. Fixed overlap weights. Intervals use 2,000 editor resamples within cell.',
        rows,'Tied revisions are excluded. Later changes are censored at the archive boundary. The gap measures neither stress nor retrospective endorsement.',intervals=ci)

def run(u,d):
    require(u in ('CALLOUT-revert','COOL-edits'),'Outside scope')
    return reverts() if u=='CALLOUT-revert' else cooling()
