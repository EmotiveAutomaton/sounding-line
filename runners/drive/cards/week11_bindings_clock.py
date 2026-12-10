"""Public diary binding units for Round 42. Only whitelisted rating and clock fields are read.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2 and 3. Gates, null/alternative/direction: An undocumented field falsely raises support if admitted by name. Under the null,
an absent item or unqualified category yields no fit. Under the alternative the provider
defines the item, its administration and its scale, and distinct respondents contribute.
Failure direction: wrongly treating fear as stress yields a false positive for stress-item availability. Including skipped answers inflates occasion support. Verdict bands per arm, exhaustive: bound, absent, or unresolved.
A binding describes the design and issues no scientific verdict.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import re
import numpy as np
import pandas as pd
import pymupdf
from runners.stage14.common import read,atomic,filehash
from . import week10_trd1 as predecessor
from . import week11_bundle as bundle
UNITS={'TRC1-bind','RGE1-bind','ANG1-bind','STR2-bind'}
KIND={1:'job-related task or chore',2:'private task or chore',3:'leisure activity'}
PARTNER={1:'supervisor',2:'employee',3:'co-worker',4:'client, customer or patient',5:'friend or acquaintance',6:'partner',7:'own child',8:'parent',9:'sibling',10:'other relative',11:'other person'}
BRANCH=['proud','superior','excluded','envious','resentful','ashamed','insecure','relaxed','pleasure','activity']
ONE=['pleasant','bored','motivated','comfort']
def root():return predecessor.sources()[1].parents[3]
def diary(k):
    result,=(root()/('open/openesm-'+k)/'raw').glob('*_ts.tsv')
    return result
def book(k):return predecessor.sources()[0].parent/('Codebook_EMOTIONS_Study'+('2' if k=='0057' else '1')+'_Wave1.pdf')
def files(unit):
    unit=unit.removesuffix('-clock1')
    z={}
    def add(p,h=None):z[p]=h or filehash(p)
    if unit=='STR2-bind':
        d=root()/'open/neubauer-need-diary-ewhvs'
        add(d/'MANIFEST.json');add(d/'SCHEMA.json')
        add(d/'raw/data dictionary.docx','25790696464865e4d4ac3a39995e9c9bf3ed504ea34f40c103b233b8129f06d1')
        add(bundle.gear.AUTHORITY.parents[1]/'week9/PACKET.md')
    else:
        codes={'ANG1-bind':['0057','0056'],'RGE1-bind':['0057','0056','0062','0072'],'TRC1-bind':['0057']}[unit]
        for k in codes:
            p=diary(k);meta=p.parents[1]/'SOURCE.json'; matches=[d for d in read(meta)['retrieved'] if Path(d.get('path','')).name==p.name]
            h,={f['sha256'] for f in matches};add(p,h);add(meta)
            if k in ('0056','0057'):add(book(k),predecessor.CODEBOOK_HASH if k=='0057' else None)
            else:add(p.parents[1]/'DOCUMENTED_METADATA.json')
        add(predecessor.NOTE)
    return z
def design(unit):
    if unit.removesuffix('-clock1') not in UNITS:raise ValueError(unit)
    f=files(unit)
    return dict(inputs=[*f,Path(predecessor.__file__)],expected=f,peak=.8,cap=1500,operations=['execute'],source='Held provider dictionaries and class P diary rating exports')
def get(k,cols):
    # Never load demographics, names, free text, or raw response records into reports.
    return pd.read_csv(diary(k),sep='\t',usecols=list(dict.fromkeys(cols)),dtype={'id':str},low_memory=False)
def validate(f,k):
    if f['id'].isna().any():raise ValueError('Missing respondent key')
    for c in ('day','beep'):
        if c in f and (f[c].isna().any() or (f[c]%1!=0).any()):raise ValueError(k+' invalid '+c)
    if 'interaction' in f and not f.interaction.dropna().isin([1,2]).all():raise ValueError('Unknown branch')
def pages(k):
    with pymupdf.open(book(k)) as doc:return [' '.join(p.get_text().split()) for p in doc]
def marks(frame):
    i=frame.interaction.eq(1);o=frame.interaction.eq(2)
    def paired(n):return frame['int_'+n].where(i,frame['occup_'+n].where(o))
    return pd.DataFrame(dict(Competence=paired('success'),Respect=((frame.status_admired+frame.status_respected-frame.status_criticised-frame.status_ignored)/2).where(i),
        Belonging=7-paired('lonely'),Stress=frame.overwhelmed.where(o),PLAY=frame.fun.where(o),FEAR=paired('anxious'),SADNESS=paired('sad'),SEEKING=paired('enthusiastic'),CARE=frame.beh_help.where(i),
        **{('active' if n=='activity' else n):paired(n) for n in BRANCH},**{n:frame[n].where(i if n=='comfort' else o) for n in ONE}))
def trc_fields():
    both=['success','lonely','anxious','sad','enthusiastic',*BRANCH]
    return ['id','day','beep','interaction','status_admired','status_respected','status_criticised','status_ignored','overwhelmed','fun','beh_help',*ONE,*[prefix+n for n in both for prefix in ('int_','occup_')]]
def reliability(x,id,day):
    a=pd.DataFrame(dict(v=x,id=id,odd=day%2)).dropna()
    n=a.groupby('id').v.count()
    ok=n[n>=4].index; m=a[a.id.isin(ok)].groupby(['id','odd']).v.mean().unstack().reindex(columns=[0,1]).dropna()
    r=m[0].corr(m[1]) if len(m)>1 else np.nan
    return dict(rows=len(a),people_four=len(ok),both_halves=len(m),odd_even=None if not np.isfinite(r) else float(r),spearman_brown=None if not np.isfinite(r) or 1+r<=0 else float(2*r/(1+r)))
def pairs(frame,cols,episode=None):
    f=frame.sort_values(['id','day','beep']).copy()
    if f.duplicated(['id','day','beep']).any():raise ValueError('Duplicate occasion key')
    g=f.shift(-1); take=f.id.eq(g.id)&g.day.sub(f.day).between(0,1)
    take &= f[cols].notna().all(axis=1)&g[cols].notna().all(axis=1)
    if episode is not None:ep=episode.reindex(f.index).fillna(False)&take
    else:ep=take & False
    return f,take,ep
def support(v,ids):return {'rows':int(v.notna().sum()),'people':int(ids[v.notna()].nunique())}
def categories(frame):
    a=frame.loc[frame.interaction.eq(1)];n=len(a)
    p=a[[f'interaction_partner{i}' for i in range(1,6)]].bfill(axis=1).iloc[:,0]
    def counts(v,lab):
        if not v.dropna().isin(lab).all():raise ValueError('Label outside provider key')
        return {str(c):dict(label=l,rows=int(v.eq(c).sum()),people=int(a.id[v.eq(c)].nunique())) for c,l in lab.items()}
    stats=counts(a.type_interaction,KIND);partners=counts(p,PARTNER)
    good=sum(v['rows']>=n/20 for v in stats.values())
    return dict(people=int(a.id.nunique()),rows=n,type_codes=stats,partner_codes=partners,
                chosen='type_interaction' if 3<=good<=8 else 'first reported partner',rare_partner_codes=[k for k,v in partners.items() if v['rows']<n/50],sufficient_type_codes=good)
def usable_clock(f,prompt):
    keys=['id','day']+(['beep'] if prompt else [])
    present=f[keys].notna().all(axis=1)
    for k in keys[1:]:present &= f[k].mod(1).eq(0)
    duplicate=(present & f.loc[present].duplicated(keys,keep=False).reindex(f.index,fill_value=False)) if prompt else present & False
    return f.loc[present & ~duplicate].copy(),dict(input_rows=len(f),missing_or_nonintegral=int((~present).sum()),ambiguous_duplicate=int(duplicate.sum()),usable_rows=int((present & ~duplicate).sum()))
def fixture():
    test=pd.DataFrame(dict(id=['a']*4,day=[1]*4,beep=[1,None,3,3]))
    left,nums=usable_clock(test, True);assert len(left)==1 and nums['ambiguous_duplicate']==2 and nums['missing_or_nonintegral']==1

    x=pd.Series([2.,4.,4.,6.,4.,6.,6.,8.]);n=reliability(x,['a']*4+['b']*4,pd.Series([1,2,3,4]*2))
    assert n['people_four']==2 and n['odd_even']>.99
    f=pd.DataFrame(dict(id=['a']*3,day=[1,2,4],beep=1,v=[1.,3.,4.]))
    _,p,e=pairs(f,['v']);assert p.tolist()==[True,False,False]
    return dict(eligibility=True,actual_day_gaps=True,known_odd_even=True)
def run(unit,d,mode):
    if unit not in UNITS or mode!='execute':raise ValueError(unit)
    out=dict(unit=unit,source_class='P')
    if unit=='STR2-bind':
        p=root()/'open/neubauer-need-diary-ewhvs';key=read(p/'SCHEMA.json')['affect_table2_item_crosswalk']
        with ZipFile(p/'raw/data dictionary.docx') as z:tree=ET.fromstring(z.read('word/document.xml'))
        ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        table={re.sub(r'\s+','',c[0]):c[1] for tr in tree.findall('.//w:tr',ns) if len(c:=[' '.join(''.join(x.itertext()) for x in cell.findall('.//w:t',ns)) for cell in tr.findall('w:tc',ns)])==2}
        expected=[8,10,9,7,6];names=['afraid','nervous','upset','hostile','ashamed']
        for j,i in enumerate(expected,1):
            assert re.search(r'item\s+'+str(i)+r'\s+in',table['na'+str(j)],re.I) and key['na'+str(j)]==i
        text=(bundle.gear.AUTHORITY.parents[1]/'week9/PACKET.md').read_text('utf8')
        assert ', '.join(names) in text
        # Check the full dictionary, retaining only evidence about possible evening stress fields.
        candidates=[k for k,v in table.items() if re.search(r'\b(stress(ed)?|strain(ed)?|tension|overwhelm(ed)?)\b',v,re.I)]
        if candidates:raise ValueError('Candidate item requires manual timing review: '+','.join(candidates))
        out.update(variables=dict(zip(['na'+str(i) for i in range(1,6)],names)),source_item_numbers=expected,admitted_stress_items=0,registered_negative_items=5,decision='No evening stress item. Close the fit on this source and retain the second-diary branch.',basis='Dictionary maps the five negative items to Thompson Table 2. The other evening ratings measure positive affect or need satisfaction and dissatisfaction.')
    elif unit.startswith('TRC1-bind'):
        ps=pages('0057');terms=' '.join(ps[15:20]);fields=trc_fields()
        for c in fields:
            if c not in ['id','day','beep','interaction'] and c not in terms:raise ValueError('Codebook field unresolved: '+c)
        f=get('0057',fields); out['clock_rows_excluded']=int(f.day.isna().sum());f=f.dropna(subset=['day']).drop(columns=['beep']);validate(f,'0057');m=marks(f)
        out['marks']={k:dict(**reliability(m[k],f.id,f.day),interaction_answers=int(m[k][f.interaction.eq(1)].count()),other_answers=int(m[k][f.interaction.eq(2)].count())) for k in m}
        out.update(decision='Mark bindings completed. Activity is the calm–activated slider. CARE is a reported act and descriptive only.',people=int(f.id.nunique()),pages='16–19',items=len(m.columns))
    elif unit=='ANG1-bind':
        out['diaries']={};out['clock_audit']={}
        for k in ('0057','0056'):
            ps=pages(k);text=' '.join(ps)
            for word in ['type_interaction','interaction_partner','leisure activity','Co-worker','Supervisor']:
                if word.lower() not in text.lower():raise ValueError(k+' missing documented label '+word)
            f=get(k,['id','interaction','type_interaction',*[f'interaction_partner{i}' for i in range(1,6)]])
            validate(f,k);out['diaries'][k]=categories(f)
        out['decision']='The selection rule was evaluated separately in both codebooks and both diaries.'
    else:
        out['diaries']={};out['clock_audit']={}
        for k in ('0057','0056'):
            extra=['comfort','int_excluded'] if k=='0057' else []
            fields=['int_angry','int_sad','status_admired','status_respected','status_criticised',*extra]
            ps=pages(k); txt=' '.join(ps)
            if not all(c in txt for c in fields):raise ValueError('Unbound interaction item')
            f=get(k,['id','day','beep','interaction',*fields]);f=f[f.interaction.eq(1)].copy();f,out['clock_audit'][k]=usable_clock(f,True);validate(f,k)
            f['respect']=(f.status_admired+f.status_respected)/2;cols=['int_angry','int_sad','respect']
            if extra:
                conn='comfort' if f.comfort.notna().any() else '7 minus int_excluded';f['connection']=f.comfort if conn=='comfort' else 7-f.int_excluded;cols+=['connection']
            else:conn='No connection measure; partial descriptive table only'
            base,p,e=pairs(f,cols,f.int_angry.gt(1)&f.status_criticised.gt(1))
            out['diaries'][k]=dict(people=int(f.id.nunique()),rows=len(f),pairs=int(p.sum()),episode_pairs=int(e.sum()),pairs_people=int(base.id[p].nunique()),connection=conn,anger_at_floor=float(base.loc[p,'int_angry'].eq(1).mean()),respect_at_ceiling=float(base.respect.shift(-1)[p].eq(6).mean()),item_support={c:support(f[c],f.id) for c in fields})
        for k,a,b in [('0062','angry_daily','sad_daily'),('0072','parent_angry','parent_sad')]:
            cols=[a,b,'unappreciated','connected'];f=get(k,['id','day',*cols]);f,out['clock_audit'][k]=usable_clock(f,False);validate(f,k)
            day=f.groupby(['id','day'],as_index=False)[cols].mean().dropna(subset=cols);day['beep']=1
            base,p,_=pairs(day,cols)
            out['diaries'][k]=dict(people=int(day.id.nunique()),complete_person_days=len(day),consecutive_pairs=int(p.sum()),paired_people=int(base.id[p].nunique()),item_support={c:support(f[c],f.id) for c in cols})
        out['decision']='Interaction and consecutive-day denominators counted separately. The crossed comparison cannot run on 0056.'
    atomic(d/'execute_SUMMARY.json',out)
def check(unit,d):
    p=d/'execute_SUMMARY.json';r=read(p)
    assert r['unit']==unit and r['decision']
    return {p.name:filehash(p)}
