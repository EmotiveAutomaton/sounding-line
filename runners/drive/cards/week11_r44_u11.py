"""U11. Ratio contrasts for the preregistered trait arrows.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on known answers, silent bands L73 and gate direction L132.
Gates, null/alternative/direction: under the null a level or common scale shift
can increase a single moderation but should cancel in a proportional contrast.
Under the alternative the target steepens more than strong comparison slopes.
Weak denominators can inflate the ratio upward, so screen without the trait.
Verdict bands per arm, exhaustive: missing strong features or an unstable
denominator void the comparison. A positive interval clearing margin and
deal band meets it. A null-compatible result below a recoverable size misses.
Other results cannot say. Descriptions have no directional verdict.
"""
from pathlib import Path
import os
import subprocess
import sys
import time
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_diary as diary
from .week11_r44_common import design_for,summary,check,result,op,bundle_file,BUNDLE

BAD='angry anxious ashamed envious excluded insecure lonely resentful sad'.split()
ARROWS={'E':('Extraversion','int_success',['status_respected']),
        'A':('Agreeableness','pleasure6',['comfort']),
        'C':('Conscientiousness','pleasure6',['int_success']),
        'N':('Neuroticism','int_anxious',['status_criticised','status_sidelined','status_ignored'])}


def design(u):
    if u.startswith('U11-facets-') and u!='U11-facets-Conscientiousness':
        from . import week11_r44_facets as facets
        return facets.design(u)
    if u=='U11-facets-Conscientiousness':
        pins=diary.pins('U11-bind')
        for path in [Path(diary.__file__),bundle_file('ops/op_pairs.py')]:
            pins[path]=filehash(path)
        if diary.diary.FACETS!={'Organization':(-3,18),'Productiveness':(-8,23),'Responsibility':(13,-28)}:
            raise ValueError('Signed pairs differ from T23')
        check_joint()
        return design_for('OpenESM 0057, T23 three two-item scores and the U11-C outcome',
                          ['T23-facets-bind','U11-bind','U11-C'],pins,cap=25000,peak=3.)
    if u=='U11-levels':
        from . import week11_r44_levels as levels
        return levels.design()
    if u in ('U11-replay','U11-replay-repair1'):
        from . import week11_r44_conditional as replay
        case=pd.DataFrame(dict(answer=[1,6,2,5],person=[0,0,1,1]),index=[1,3,8,10])
        test=replay.expand(case.answer,np.ones((4,1)),case.person,case.person.to_numpy())
        assert list(test[-1])==[0]*5+[1]*3
        pins=diary.pins('U11-bind')
        pins.update(replay.pins())
        pins[Path(diary.__file__)]=filehash(Path(diary.__file__))
        pins[bundle_file('ops/op_pairs.py')]=filehash(bundle_file('ops/op_pairs.py'))
        return design_for('OpenESM 0057 interaction anxiety, independent conditional logit at five thresholds',
                          ['U11-bind','U11-N-anxious'],pins,cap=7197 if u.endswith('repair1') else 7200,peak=3.0)
    k='0056' if '0056' in u else '0057'
    bind='U11-bind'+('-0056' if k=='0056' else '')
    deps=[bind]
    if u in ('U11-halves','U11-band'):
        deps+=['U11-A','U11-C']
        if u=='U11-halves':
            deps+=['U10-clock','U11-E','U11-N-anxious','U11-N-bad']
        pins=diary.pins(bind)
        for path in [Path(diary.__file__),bundle_file('ops/op_pairs.py')]:
            pins[path]=filehash(path)
        label='odd and even study days' if u=='U11-halves' else 'ten bands and uncut pleasure'
        return design_for('OpenESM 0057 descriptive stability on '+label,deps,pins,
                          cap=25000,peak=4.0 if u=='U11-halves' else 2.5)
    if not u.startswith(('U11-cal-','U11-table-')):
        if u[4:] not in ['N-anxious','N-bad','N-anxious-0056','N-bad-0056','E','A','C']:
            raise ValueError('Separate secondary operator required')
        deps.append('U11-cal-'+u[4:].replace('-bad','-anxious'))
    pins=diary.pins(bind)
    for path in [Path(diary.__file__),bundle_file('pf_arrow.py'),bundle_file('ops/op_pairs.py')]:
        pins[path]=filehash(path)
    return design_for('OpenESM '+k+' complete interaction traits and source-sized registered arrow worlds',deps,pins,
                      cap=25000,peak=4.0 if '-bad' in u else 2.5)


def contrast(own,others):
    return [[1/len(own),f+':mod',f] for f in own]+[[-1/len(others),f+':mod',f] for f in others]


def joint_form(base,mods,cols,own,others):
    # Expand both product blocks at once. The slope denominators and the
    # covariance for the difference must all come from this one joint fit.
    labels=list(mods)
    if len(labels)!=2 or base.shape[1]!=len(cols):
        raise ValueError('Expected two facet axes')
    blocks=[base]
    names=list(cols)
    ratios={}
    for label in labels:
        blocks.append(base*mods[label].to_numpy()[:,None])
        names.extend([label+'.'+col for col in cols])
        ratios[label]=[[weight,label+'.'+col,col] for weight,_,col in contrast(own,others)]
    ratios['difference']=ratios[labels[0]]+[[-w,num,den] for w,num,den in ratios[labels[1]]]
    return np.column_stack(blocks),names,ratios


def check_joint():
    operator=op('pairs')
    x=np.array([[1.,4.],[2.,3.]])
    d,names,ratios=joint_form(x,pd.DataFrame({'left':[2.,-1.],'right':[0.,3.]}),['a','b'],['a'],['b'])
    np.testing.assert_equal(d,[[1,4,2,8,0,0],[2,3,-2,-3,6,9]])
    # Left: .8/2 - .4/4 = .3. Right: .2/2 - .8/4 = -.1.
    coeff=np.array([2.,4.,.8,.4,.2,.8])
    val,grad,weak=operator._ratio_contrast(ratios['difference'],coeff,np.eye(6)*.01,
                                          {v:k for k,v in enumerate(names)})
    assert not weak and np.isclose(val,.4)
    np.testing.assert_allclose(grad,[.15*-1,-.025,.5,-.25,-.5,.25])


def facet_c(f,features,operator):
    # U11-bind already checks these against the signed source pairs.
    scores=pd.read_csv(diary.FACETS,sep='\t',dtype={'id':str}).set_index('id')
    if not scores.index.is_unique or scores.index.hasnans:
        raise ValueError('Invalid T23 roster')
    cols=features+['int_success']
    _,out,own=ARROWS['C']
    both=['Productiveness','Organization']
    cells={}
    for label in [*diary.diary.FACETS,'joint']:
        joint=label=='joint'
        usable=scores[both].dropna() if joint else scores[[label]].dropna()
        x,first,strong=initial(operator,f,cols,usable.iloc[:,0],[out],own)
        comparisons=[c for c in strong if c not in own]
        valid=bool(comparisons and set(own)<=set(strong))
        cell=dict(first=first,people=x.person.nunique(),rows=len(x),comparisons=comparisons,
                  screen_passed=valid)
        cells[label]=cell
        if not valid:
            continue
        if joint:
            common=usable.loc[usable.index.isin(f.dropna(subset=cols).id)]
            mods=((common-common.mean())/common.std()).reindex(x.id)
            np.testing.assert_allclose(mods.iloc[:,0],x['mod'])
            data,names,rc=joint_form(x[cols].to_numpy(float),mods,cols,own,comparisons)
            cell['fit']=operator.run(x.answer,data,x.stratum,cluster=x.person,x_names=names,
                                     ratio_contrasts=rc,linear=True,seed=0)
        else:
            cell['fit']=operator.run(x.answer,x[cols],x.stratum,cluster=x.person,mod=x['mod'],
                            x_names=cols,n_deal=200,seed=0,ratio_contrasts={'own':contrast(own,comparisons)},
                            linear=True)
    return cells


def stability_inputs(u,f):
    if u=='U11-band':
        if not f.int_pleasure.dropna().between(0,100).all():
            raise ValueError('Invalid pleasure slider')
        ten=(1+np.floor(f.int_pleasure/10)).clip(upper=10)
        for label,scale in [('ten',ten),('uncut',f.int_pleasure)]:
            yield label,f.assign(pleasure6=scale),('A','C')
    elif u=='U11-halves':
        if f.day.isna().any() or not f.day.mod(1).eq(0).all():
            raise ValueError('Missing or non-integral study day')
        for label,parity in [('odd',1),('even',0)]:
            yield label,f.loc[f.day.mod(2).eq(parity)],('E','N-anxious','N-bad','A','C')
    else:
        raise ValueError(u)


def fixture():
    c=contrast(['a'],['b','c'])
    b=np.array([x[0] for x in c])
    assert b.sum()==0 and np.isclose(b@[.5,.2,.2],.3)
    assert op('pairs').verdict(dict(void=True),'own','above')=='void'
    f=pd.DataFrame(dict(day=[1,2,4,7,8,8],int_pleasure=[0.,9.9,10.,90.,100.,np.nan]))
    (_,ten,_),(_,uncut,_)=stability_inputs('U11-band',f)
    np.testing.assert_allclose(ten.pleasure6,[1,1,2,10,10,np.nan],equal_nan=True)
    np.testing.assert_allclose(uncut.pleasure6,f.int_pleasure,equal_nan=True)
    (_,odd,_),(_,even,_)=stability_inputs('U11-halves',f)
    assert odd.index.tolist()==[0,3] and even.index.tolist()==[1,2,4,5]
    return dict(common_scale_cancels=True,own_difference=.3,void_preserved=True,
                day_gaps_preserved=True,slider_endpoints_and_missing=True)


def world(d,u,params):
    table=d/'pf_arrow.txt'
    if table.exists():
        raise FileExistsError(table)
    env={k:v for k,v in os.environ.items() if not k.startswith('PF_')}
    env.update({'PF_'+k:str(v) for k,v in params.items()},PF_OUT=str(table.resolve()),PF_REP='20')
    t=time.monotonic()
    with (d/'calibration.log').open('xb') as log:
        subprocess.run([sys.executable,'-B',str(bundle_file('pf_arrow.py'))],cwd=BUNDLE,
                       env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
    seconds=time.monotonic()-t
    lines=table.read_text().splitlines()
    margin,=[float(line.split('\t')[2]) for line in lines if '\tm_own\t' in line]
    size,=[line.split('\t')[-1] for line in lines if '\tsmallest own steepening' in line]
    return dict(settings=params,margin=margin,smallest=None if size=='none' else float(size),
                minutes=seconds/60,table=table.name,table_sha256=filehash(table),decision='calibration',
                limit='The three-feature constructed calibration omits the empirical deal band.')


def initial(operator,f,features,trait,outcomes,own):
    f=f.dropna(subset=features)
    scored=trait.loc[trait.index.isin(f.id)].dropna()
    joined=f[f.id.isin(scored.index)].copy()
    x=joined.melt(id_vars=['id',*features],value_vars=outcomes,var_name='feeling',value_name='answer').dropna()
    x['person']=pd.factorize(x.id)[0]
    x['stratum']=pd.factorize(pd.MultiIndex.from_frame(x[['id','feeling']]))[0]
    x['mod']=x.id.map((scored-scored.mean())/scored.std())
    first=operator.run(x.answer,x[features],x.stratum,cluster=x.person,x_names=features,linear=False)
    strong=[] if first['void'] else [c for c in features if abs(first['coef'][c]['est'])>=5*first['coef'][c]['se']]
    return x,first,strong


def calibrate(d,u,f,x,own,comparison,first):
    by=f.groupby('id').size()
    quants=by.quantile([0,.25,.5,.75]).tolist()
    rank=lambda s:abs(first['coef'][s]['est'])
    near=sorted(comparison,key=rank)
    names=[min(own,key=rank),near[0],near[min(1,len(near)-1)]]
    shares=[x[c].value_counts(normalize=True).reindex(range(1,7),fill_value=0).tolist() for c in names]
    settings=dict(P=len(by),TRAIT=x.person.nunique()/len(by),QUART=','.join(map(str,quants)),
                  NMAX=int(by.max()),SHAPES='pile' if x.answer.eq(1).mean()>.5 else 'open',
                  XSHARES=';'.join(','.join(map(str,row)) for row in shares))
    for c,name in zip('ABC',names):
        settings['B'+c]=first['coef'][name]['est']
    return dict(ordered_features=names,**world(d,u,settings))


def stability(u,f,features,scores,operator):
    cells={}
    for group,frame,keys in stability_inputs(u,f):
        for key in keys:
            trait,outcome,own=ARROWS[key[0]]
            ys=['int_'+v for v in BAD] if key=='N-bad' else [outcome]
            cols=features+(['int_success'] if key=='C' else [])
            x,first,strong=initial(operator,frame,cols,scores[trait],ys,own)
            comparison=[v for v in strong if v not in own]
            weak=[v for v in own if v not in strong]
            cell=dict(first=first,people=x.person.nunique(),rows=len(x),weak=weak,
                      comparisons=comparison,screen_passed=bool(comparison and not weak))
            cells[group+'-'+key]=cell
            if not cell['screen_passed']:
                continue
            contrasts={'own':contrast(own,comparison)}
            if len(own)>1:
                contrasts.update({v:contrast([v],comparison) for v in own})
            cell['fit']=operator.run(x.answer,x[cols],x.stratum,cluster=x.person,mod=x['mod'],
                                     x_names=cols,n_deal=200,seed=0,linear=True,ratio_contrasts=contrasts)
    return cells


def run(u,directory,mode):
    if u.startswith('U11-facets-') and u!='U11-facets-Conscientiousness':
        from . import week11_r44_facets as facets
        return facets.run(u,directory)
    if u=='U11-levels':
        from . import week11_r44_levels as levels
        return levels.run(u,directory)
    k='0056' if '0056' in u else '0057'
    table=u.startswith('U11-table-')
    cal=u.startswith('U11-cal-')
    f=diary.interactions(k)
    features=[c for c in diary.diary.FEATURES if c in f]
    scores=diary.scores(k)
    operator=op('pairs')
    if u=='U11-facets-Conscientiousness':
        summary(directory,u,cells=facet_c(f,features,operator),decision='description',
                limit='Each facet rests on two items with no calibration at that reliability. '
                      'The same mood can affect features and feelings at one prompt. '
                      'The joint comparison only covers people with both facet scores.')
        return
    if u in ('U11-halves','U11-band'):
        cells=stability(u,f,features,scores,operator)
        summary(directory,u,cells=cells,decision='description',
                limit='The same people can contribute to both fits. A short questionnaire measures each trait. '
                      'Mood can influence both ratings at a prompt. Related traits and the available comparison '
                      'features can change the contrast. These stability checks have no calibrated verdict.')
        return
    if u in ('U11-replay','U11-replay-repair1'):
        from . import week11_r44_conditional as replay
        trait,outcome,own=ARROWS['N']
        x,first,_=initial(operator,f,features,scores[trait],[outcome],own)
        prior=result('U11-N-anxious')['cells'][trait]
        if len(x)!=prior['rows'] or x.person.nunique()!=prior['people'] or first['counts']!=prior['first']['counts']:
            raise ValueError('Changed anxiety roster')
        z=x[features].to_numpy(float)
        xy=np.column_stack([z,z*x['mod'].to_numpy(float)[:,None]])
        names=features+[v+':mod' for v in features]
        summary(directory,u,reports=len(x),**replay.compare(x.answer,xy,x.stratum,x.person.to_numpy(),names,prior['fit']))
        return
    if table:
        outcome=u.split('table-')[-1].removeprefix('0056-').replace('-','_')
        names=list(scores.columns)
        own=[]
    else:
        key=u.removeprefix('U11-').removeprefix('cal-')[0]
        trait,outcome,own=ARROWS[key]
        names=[trait]
        if key=='C':
            features.append('int_success')
    outcomes=['int_'+q for q in BAD if 'int_'+q in f] if '-bad' in u else [outcome]
    cells={}
    for name in names:
        x,first,strong=initial(operator,f,features,scores[name],outcomes,own)
        comparison=[v for v in strong if v not in own]
        weak=[c for c in own if c not in strong]
        cells[name]=dict(first=first,weak=weak,comparisons=comparison,people=x.person.nunique(),rows=len(x))
        if weak or not comparison or (table and len(strong)<2):
            cells[name]['word']='void'
            continue
        if cal:
            info=calibrate(directory,u,f.dropna(subset=[outcome,*features]),x,own,comparison,first)
            summary(directory,u,cells=cells,**info)
            return
        if table:
            rc={c:contrast([c],[v for v in strong if v!=c]) for c in strong}
        else:
            rc={'own':contrast(own,comparison)}
            if len(own)>1:
                rc.update({c:contrast([c],comparison) for c in own})
        if not table:
            reference='U11-cal-'+u[4:].replace('-bad','-anxious')
            caldata=result(reference)
            if caldata['decision']=='void':
                cells[name]['word']='void'
                continue
        fit=operator.run(x.answer,x[features],x.stratum,cluster=x.person,mod=x['mod'],x_names=features,
                         n_deal=50 if table else 200,seed=0,linear=True,ratio_contrasts=rc)
        cells[name].update(fit=fit,word='description' if table else operator.verdict(fit,'own','above',
                           m=caldata['margin'],s_min=caldata['smallest'],which='ratio_contrast'))
        if not table:
            cells[name].update(calibration=reference,margin=caldata['margin'],smallest=caldata['smallest'])
    summary(directory,u,cells=cells,decision='description' if table else cells[names[0]]['word'],
            limit='Same-prompt ratings can share mood. '+('The anxious calibration is a stand-in for the stack.' if '-bad' in u else 'Features are limited to those asked.'))
