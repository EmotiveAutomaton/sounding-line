"""SPEECH-3. Descriptive fallback after a failed component screen.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, assigning zero to
a structural skip biases setting differences in the positive direction.
Under the alternative, unmatched people can hide a real setting difference
and bias power in the negative direction. Require the original routing,
shared people and aligned draws in both settings. The planted rating
contrast must remain positive after swapping comment order.
Verdict bands per arm, exhaustive: reject mismatched identities and failed
fits. Withhold sparse cells. No apparent gain can rescue the calibration.
"""
from pathlib import Path
from time import process_time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from runners.stage14.common import atomic,freeze,now,read
from . import week16 as w,week16_audit as audit,week16_bind_speech as bind
from . import week16_speech_mixture as mix, week16_tobit as tobit
from .week15 import digest,require


PLAN=w.DESIGN/'SPEECH_3_DESCRIPTION.md'
PROXIES=('insecurity and shame','sadness group','anger and resentment')
CODES={'0057':(64810,2272,1678),'0056':(29512,327,307)}
PAIRS={'fear':['fear'],'sadness or grief':['sadness','grief'],
       'anger or annoyance':['anger','annoyance'],'curiosity or confusion':['curiosity','confusion']}
PHQ=('worrying','nervous','depressed','stressed')
GAINS=('gain vs threat','gain vs stress','gain vs threat and sadness')
HOLD='The calibration did not separate component effects from a common mood or reporting error.'


def sources():
    files=bind.files()
    return [*files[-3:],files[8]]


def inputs(u):
    paths=sources()
    d=w.completed('SPEECH-3-cal')
    return [PLAN,*(Path(m.__file__) for m in (mix,mix.integral,tobit,mix.bank,bind,bind.s)),
            *audit.registered('SPEECH-bind',paths),*bind.s.pinned([*bind.KEYS[8:11],bind.KEYS[6]],paths),
            *[d/f for f in ('RESULT.json','COMPLETE.json','CHECKS.json')]]


def scale(t,cols,top=6,base=1):
    a=t[cols].to_numpy(float)
    require(np.isfinite(a).all() and (a==np.floor(a)).all() and np.min(a)>=base and
            np.max(a)<=top,'Unknown response scale or missing data')
    return (a.mean(axis=1)-base)/(top-base)


def diary_columns(code):
    cols=['id','interaction','intellectual','concentrated','overwhelmed']
    if code=='0057':
        cols+=['corona_thinking','corona_research']
    for prefix in ('int_','occup_'):
        cols+=[prefix+s for s in ['insecure','ashamed','angry','resentful','sad','relaxed','anxious']]
        if code=='0057':
            cols+=[prefix+'lonely',prefix+'excluded']
    return cols


def frame(t,cols,y,ids):
    freq=t.groupby('id',sort=True).size()
    require(np.array_equal(freq.index,ids) and t.id.is_monotonic_increasing,'Unpaired diary people')
    return mix.Sample(np.column_stack([np.ones(len(t)),*cols]),y,freq.to_numpy())


def assign(t,prefix,ids,code,expanded=False):
    require(prefix in ('int_','occup_') and (not expanded or prefix=='occup_'),'Unsupported route')
    task=prefix=='occup_'
    u=t.loc[t.id.isin(ids)&t.interaction.eq(2 if task else 1)].sort_values('id',kind='stable')
    def item(*cols):
        return scale(u,[prefix+k for k in cols])
    sad=item('sad','lonely','excluded') if code=='0057' else item('sad')
    x=[item('insecure','ashamed'),sad,item('angry','resentful')]
    stress=1-item('relaxed')
    labels=list(PROXIES)
    if expanded:
        cols=['intellectual','concentrated']
        if code=='0057':
            cols.append('corona_thinking')
        x.append(scale(u,cols))
        labels.append('task scanning')
        if code=='0057':
            x.append(scale(u,['corona_research'],top=2))
            labels.append('research code two minus one')
        stress=(stress+scale(u,['overwhelmed']))/2
    x.append(stress)
    labels.append('overwhelm and low relaxation' if expanded else 'low relaxation')
    return frame(u,x,5*item('anxious'),ids),labels


def interval(x):
    lo,hi=np.quantile(x,[.025,.975])
    return [float(x.mean()),float(lo),float(hi)]


def collect(tag,people,obs,labels,result):
    point,draws,rivals=result
    m=len(labels)
    require(len(point)==m and draws.shape==(2000,m) and rivals.shape==(200,2,m)
            and np.isfinite(point).all() and np.isfinite(draws).all() and
            np.isfinite(rivals).all() and people>=11,'Incomplete diary comparisons')
    rows=[]
    for j,key in enumerate(labels):
        rows.append(dict(panel=tag,term=key,people=int(people),obs=int(obs),
                         estimate=[float(point[j]),*interval(draws[:,j])[1:]],
                         gaussian=interval(rivals[:,0,j]),noise=interval(rivals[:,1,j])))
    return rows


def ryvkina(code,path,binding,progress):
    t=pd.read_csv(path,sep='\t',usecols=diary_columns(code))
    require(t.id.notna().all() and t.interaction.isin([1,2]).all(),'Missing routing key')
    social=t.interaction.eq(1)
    for route,mask in [('int_',social),('occup_',~social)]:
        for field in ('anxious','insecure','sad','angry','resentful'):
            name=route+field
            require(t[name].notna().equals(mask) and
                    bind.s.count(code+'.'+name,t.id,mask) in binding,'Changed routing')
    require(t.loc[social,['intellectual','concentrated','overwhelmed']].isna().all().all(),
            'Social activity questions need reinspection')
    ids=np.intersect1d(t.id[social],t.id[~social])
    require((len(t),t.id.nunique(),len(ids))==CODES[code],'Diary inventory')
    fold=mix.split(code,ids)
    out=[]
    common=[]
    support=0
    for name,route in [('social','int_'),('task','occup_'),('task expanded','occup_')]:
        data,keys=assign(t,route,ids,code,name=='task expanded')
        label=code+' '+name
        result=mix.describe(data,fold,label,code,progress)
        out+=collect(label,len(ids),len(data.x),keys+list(GAINS),result)
        if name!='task expanded':
            common.append(result)
            support+=len(data.x)
    contrast=tuple((v-u)[...,:4] for u,v in zip(*common))
    out+=collect(code+' task minus social',len(ids),support,[*PROXIES,'low relaxation'],contrast)
    return out


def college(path,binding,progress):
    r=pd.read_csv(path,sep='\t',usecols=['id',*PHQ])
    require(len(r)==217155 and r.id.notna().all() and all(
        bind.s.count('0040.'+field,r.id,r[field].notna()) in binding for field in PHQ),'College fields')
    t=r.dropna().sort_values('id',kind='stable')
    ids=t.id.unique()
    require(len(t)==35348 and len(ids)==218,'Different overlap')
    cols={k:scale(t,[k],5) if k=='stressed' else scale(t,[k],3,0) for k in PHQ}
    rows=[]
    for target,other in [('worrying','nervous'),('nervous','worrying')]:
        keys=[other,'depressed','stressed']
        data=frame(t,[cols[k] for k in keys],cols[target]*3,ids)
        label='0040 '+target
        result=mix.describe(data,mix.split('0040',ids),label,'0040',progress)
        names=keys+['gain vs '+other,'gain vs stressed','gain vs '+other+' and depressed']
        rows+=collect(label,len(ids),len(t),names,result)
    return rows


def votes(g,field):
    require(not g.duplicated(['id','rater_id']).any() and g.notna().all().all(),'Duplicate or missing rating')
    n=g.nervousness.astype(bool)
    require(g.groupby('id').nervousness.nunique().eq(2).all(),'No paired rating')
    if min(g.loc[n,'rater_id'].nunique(),g.loc[~n,'rater_id'].nunique())<11:
        return None
    target=g[PAIRS[field]].max(axis=1)
    counts=[]
    for mask in [~n,n]:
        v=target[mask].groupby(g.id[mask]).agg(['sum','count']).sort_index()
        counts.append(np.column_stack([(v['sum']+.5)/(v['count']+1),v['sum']/v['count']]))
    return counts[1]-counts[0]


def comments(path,binding):
    labels=['nervousness',*sum(PAIRS.values(),[])]
    raw=pq.read_table(path,columns=['id','rater_id','example_very_unclear',*labels],
                      use_threads=False).to_pandas(use_threads=False)
    require(raw.example_very_unclear.notna().all() and not raw.duplicated(['id','rater_id']).any(),
            'Unverified comment judgement')
    g=raw.loc[~raw.example_very_unclear]
    require(g[labels].isin([0,1]).all().all() and all(bind.s.count('GoEmotions.'+k,g[k]) in binding
            for k in ('id','rater_id')),'Comment support changed')
    paired=g.loc[g.groupby('id').nervousness.transform('nunique').eq(2)]
    require(paired.id.nunique()==1532,'Disagreement support changed')
    rows=[]
    for key in PAIRS:
        a=votes(paired,key)
        if a is None:
            continue
        b=mix.bootstrap('comment',a)
        for j,method in enumerate(('Dirichlet','raw')):
            rows.append(dict(panel='GoEmotions',term=method+' '+key,people=int(paired.rater_id.nunique()),
                             obs=len(a),estimate=[float(a[:,j].mean()),*interval(b[:,j])[1:]]))
    return rows


def fixture(u):
    require(mix.check(),'Missing synthetic Tobit check')
    g=pd.DataFrame(dict(id=np.repeat(np.arange(22),2),rater_id=np.arange(44),
        nervousness=[0,1]*22,fear=[0,1]*22))
    a=votes(g,'fear')
    require(np.array_equal(votes(g.iloc[::-1],'fear'),a) and
            np.allclose(a,[.5,1.]) and votes(g.iloc[:20],'fear') is None,'Rater fixture')
    return dict(gradient=True,paired=True,privacy=True,draws=2000,decision=False)


def assemble(u,d,token,replay=False):
    w.completed(w.HOLM)
    screen=read(w.completed('SPEECH-3-cal')/'RESULT.json')
    require(screen['qualified'] is False,'Reinspect failed screen')
    binding=read(w.completed('SPEECH-bind')/'RESULT.json')['rows']
    def progress(label,count):
        atomic(d/'STAGE.json',dict(at=now(),stage=label,count=count,total=200,cpu=process_time()))
    rows=[]
    for code,path in zip(('0057','0056','0040','comments'),sources()):
        f=d/('cell-'+code+'.json')
        if not replay:
            audit.registered('SPEECH-bind',[path])
            progress(code,0)
            if code in CODES:
                result=ryvkina(code,path,binding,progress)
            elif code=='0040':
                result=college(path,binding,progress)
            else:
                result=comments(path,binding)
            freeze(f,dict(token=token,code=code,data=result,sha=digest(result)))
        v=read(f)
        require(v['token']==token and v['code']==code and v['sha']==digest(v['data']),'Broken diary checkpoint')
        rows+=v['data']
    require(sum(x['panel']!='GoEmotions' for x in rows)==27+26+12 and
            sum(x['panel']=='GoEmotions' for x in rows) in (0,8) and
            all(x['people']>=11 for x in rows),'Incomplete fallback grid')
    return dict(sample=2000,rows=rows,qualified=False,retain=False,
                limit=HOLD+' These are concurrent answers. Shared questions alone support the scene comparison. '
                'The college items mix time windows. Comment resampling is conditional on the rater pool.')
