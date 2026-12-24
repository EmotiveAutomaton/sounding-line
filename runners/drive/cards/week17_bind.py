"""Workstation-only Week 17 source bindings. Never fit an outcome here.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import csv
from functools import lru_cache
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
import zipfile

from runners.stage14.common import REPO, filehash, freeze, read
from . import week17 as w
from .week15 import digest, require

BASE = Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
LOCAL = REPO/'corpora/store/external'
HERE = Path(__file__).resolve().parent
SEAL = HERE.parent/'sealed'
TMP = REPO/'.agent-state/drive-20261127/week8/TMP2_DJ_BINDING.json'
COUNT = w.RAW.parent/'drive-week8-20261127/TMP4-DP-counts-originals/gated-return/counts.csv'
S = 'seamless-interaction-tables seamless-interaction-transcript-vad-annotations seamless-interaction-audio private/candor private/candor-w16-acoustics openesm-0057 openesm-0076 '
ALSO = S+'icsi-close-talk annomi-full-transcripts openesm-0075 '
F = dict(
    DERIVE=ALSO+'ravdess-audio-validation hilton-moser-vocalizations emo-film-annotations emo-film-fmri-nonimages repository-goemotions openesm-0010 openesm-0011',
    SOCIAL=ALSO+'iq2-corpus switchboard-corpus tennis-corpus change-my-view esconv couples-daily-hassles levavi-francy-dyadic-diary',
    PERSON=S+'sun-kaufman-smillie-bfas sapa-sd7sve sapa-gu70ev twostep-planning-ctfzd casino persuasion-for-good private/pandora private/midus-m1m2m3-surveys private/midus-m2-joined',
    NONFUNG='openesm-0057 openesm-0075 couples-daily-hassles neubauer-need-diary-ewhvs',
    WASH='hauser-5727351 urai-pupil-uncertainty cabergoline-simon-ds003518 cabergoline-pst-ds004532 amphetamine-rl-ds003987 chakroun-ldopa-haloperidol-vzs63 jones-hormone-face-preference jones-hormone-disgust')
ALL = sorted(set(' '.join(F.values()).split()))
REPOS = dict(DERIVE=['week5_laughter/RETRIEVAL.json'], SOCIAL=['week5_laughter/RETRIEVAL.json','week5/stackexchange_metadata.json'],
             NONFUNG=['convokit_wiki_corpus/SOURCE.json','week5_chess/SOURCE.json','week5_chess/sha256sums.txt','week5/stackexchange_metadata.json'],
             PERSON=['week5/stackexchange_metadata.json'], WASH=[])


@lru_cache(None)
def folder(slug):
    require(slug in ALL and BASE.is_absolute(),'Unbound source')
    p=BASE/slug if slug.startswith('private/') else BASE/'open'/slug
    require(p.resolve().is_relative_to(BASE.resolve()),'Outside archive')
    return p


def inventory(u):
    family=u[4:].split('-')[0]
    return (ALL,sorted(set(sum(REPOS.values(),[])))) if family=='BIND' else (F[family].split(),REPOS[family])


def inputs(u):
    slugs,local=inventory(u)
    paths=[LOCAL/k for k in local]+[HERE/'week16_bind_speech.py', HERE/'week16_bind_person.py',
        HERE/'week6_sealed_support_v1.py', SEAL/'week6-sm-science/independent_release.py',SEAL/'r48_forms.py']
    for s in slugs:
        p=folder(s)
        paths.append(p/'SOURCE.json')
        for k in ('SCHEMA.json','MANIFEST.json','MANIFEST_20261204_T35.json','REPORTING_R48.md','CARD.md'):
            if (p/k).is_file():
                paths.append(p/k)
    if 'private/pandora' in slugs:
        paths.extend([TMP,COUNT]+[SEAL/(name+'.py') for name in
           ['week8_dp_source','week8_tmp2_source','week7_tmp1_shell','week8_tmp4']])
    return paths


for path in [HERE,SEAL/'week6-sm-science']:
    if str(path) not in sys.path:
        sys.path.insert(0,str(path))
from independent_release import Entry, decide
from runners.drive.sealed.r48_forms import choose


def alloc(groups,n=5):
    keys=sorted(groups,key=lambda k:(-groups[k],sha256(str(k).encode()).hexdigest()))
    folds=[0]*n
    assignment={}
    for key in keys:
        i=folds.index(min(folds))
        folds[i]+=int(groups[key])
        assignment[key]=i
    return assignment,folds


def roster(c):
    # No identifiers or ordered individual sizes in the return.
    sizes=sorted(map(int,c.values()))
    if len(c)<11:
        return dict(suppressed=True)
    split,totals=alloc(c)
    return dict(clusters=len(c),records=sum(sizes),median_size=sizes[len(c)//2],
                max_size=max(sizes),fold_hash=digest(sorted((str(k),j) for k,j in split.items())),
                occupied=sum(x>0 for x in totals))


def coverage(frame,key):
    counts={}
    x=frame.dropna(subset=[key])
    for name in x:
        valid=x[name].notna()
        present=x.loc[valid,key].nunique()
        absent=x.loc[~valid,key].nunique()
        if present>=11 and (absent==0 or absent>=11):
            counts[str(name)]=int(valid.sum())
    return dict(fields=list(frame.columns),nonmissing=counts,**roster(Counter(x[key])))


def forward(t):
    return t.notna() & t.shift(1).notna() & t.gt(t.shift(1))


def fixture(u):
    import pandas as pd
    group=Counter({str(i):1+i%5 for i in range(30)})
    a,f=alloc(group)
    require(alloc(dict(reversed(list(group.items()))))==(a,f) and min(f)>0,'Fold fixture')
    pop=frozenset(range(45))
    def test(size):
        e=Entry(dict(n=size),frozenset(range(size)))
        return bool(decide([(1,'test',[e])],pop,[frozenset(range(22))])[0])
    require(test(22) and not test(10) and not test(21) and not test(44),'Complement test')
    require(forward(pd.Series([1,3,3,2,None,4,6])).tolist()==[False,True,False,False,False,False,True],'Clock fixture')
    from runners.drive.sealed import week8_dp_source, week8_tmp4
    return dict(unit=u,split=digest(a),roster_floor=11,near_duplicate_refused=True,clock=True)


def one(s,pattern):
    p=list((folder(s)/'raw').glob(pattern))
    require(len(p)==1,'Ambiguous source '+s+' '+pattern)
    return p[0]


def seamless():
    import pandas as pd
    from .week16_bind_speech import parse,components
    sides=set(pd.read_csv(one('seamless-interaction-tables','assets/filelist.csv'),usecols=['file_id'],dtype=str).file_id)
    by=defaultdict(set)
    for s,k in [('seamless-interaction-transcript-vad-annotations','MANIFEST.json'),
                ('seamless-interaction-audio','MANIFEST_20261204_T35.json')]:
        for r in read(folder(s)/k)['files']:
            p=Path(r['path'])
            if p.stem in sides and len(r.get('sha256') or '')==64:
                by[p.parent.name].add(p.stem)
    linked=components(sides)
    results=[]
    for name in ['1P-IS','3P-IS']:
        ok=by[name]&by['vad']&by['transcript']&by['audio']&sides
        comp=Counter(linked[k] for k in ok)
        sizes=sorted(comp.values(),reverse=True)
        people=len({parse(k)[2] for k in ok})
        results.append(dict(source='Seamless '+name,fields=['file_id','transcript','vad','audio',name],
            format='text',manifest_matches=len(ok),people=people if people>=11 else None,
            **roster(comp),shape=sizes,eligible=len(ok)>=250 and people>=11 and len(comp)>=5))
    return results


def diary(s):
    import pandas as pd
    p=one(s,'*_ts.tsv')
    col='id day beep created_esm interaction status_criticised int_pleasure occup_pleasure overwhelmed fun int_angry occup_angry int_excluded int_lonely pleasant motivated concentrated comfort int_relaxed occup_relaxed int_success occup_success status_ignored status_respected status_admired start_time interaction_playful focus_activity date played24hr affective_valence sad anxious relaxed cheerful angry depressed happy'.split()
    data=pd.read_csv(p,sep='\t',usecols=lambda k:k in col or k.startswith('how_stressful_'),low_memory=False)
    row=dict(source=s,**coverage(data,'id'))
    if s.endswith('0076'):
        overlap=data.interaction_playful.notna() & data.focus_activity.notna()
        row['disjoint']=not bool(overlap.any())
        data=data.loc[data.interaction_playful.notna()].copy()
    if s.endswith('0057'):
        data=data.loc[data.interaction.isin([1,2])].copy()
    col=next((t for t in ('created_esm','start_time','date') if t in data),'beep')
    data['clock']=pd.to_datetime(data[col],format='mixed',utc=True,errors='coerce') if col!='beep' else data.beep
    groups=['id'] if col=='date' else ['id','day']
    data=data.sort_values(groups+['clock'],kind='stable')
    dup=data.duplicated(groups+['clock'],keep=False)
    ok=~dup & ~dup.shift(fill_value=True) & forward(data.clock)
    for name in groups:
        ok &= data[name].eq(data[name].shift())
    if col=='date':
        ok &= data.clock.diff().eq(pd.Timedelta(days=1)) & data.day.diff().eq(1)
    row.update(clock=col,ordered=roster(Counter(data.loc[ok,'id'])))
    return row


def candor():
    import pyarrow.parquet as pq
    a=folder('private/candor')/'processed/surveys/survey.parquet'
    b=folder('private/candor-w16-acoustics')/'prosody_seconds.parquet'
    require(filehash(a)=='1002f2f06e2651180c38ed27c66145ca4f3a6fd8bb4833af351c76d2f6c45f39'
            and filehash(b)=='ba302eef601500294c50a1947451e1f89c6f79892edaf4fd38994769cb10494b','Custody mismatch')
    survey=pq.ParquetFile(a)
    audio=pq.ParquetFile(b)
    keys=['conversation_id','user_id','partner_id']
    allow=keys+'pre_affect affect arousal how_enjoyable laughter i_like_you you_like_me you_are_funny i_think_your_status you_think_my_status'.split()
    own=survey.read(columns=keys,use_threads=False).to_pandas(use_threads=False)
    pairs=set(own.itertuples(index=False,name=None))
    unique=not own.duplicated(keys[:2]).any() and not own.isna().any().any()
    reciprocal=all((c,v,u) in pairs and u!=v for c,u,v in pairs)
    return dict(source='CANDOR',fields=sorted(set(allow)&set(survey.schema.names)),audio_fields=audio.schema.names,
       exact_audio=audio.metadata.num_rows==7118942,one_side=bool(unique),reciprocal=bool(reciprocal),
       disclosure='Hold counts and estimates for historical roster checks. No attention field.')

def pandora(d):
    from runners.drive.sealed import week8_dp_source as dp,week8_tmp4 as census
    from week6_sealed_support_v1 import SealedFailure
    root=folder('private/pandora')/'raw'
    pins=read(TMP)['archives']
    if not all((root/p['name']).is_file() for p in pins.values()):
        return dict(source='PANDORA',disclosure='Closed. Volume unavailable.')
    for p in pins.values():
        f=root/p['name']
        require(f.stat().st_size==p['bytes'] and filehash(f)==p['sha256'],'PANDORA source mismatch')
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        universe,groups=dp.repair(root,pins,Path(tmp))
        actual=census.forms(universe,groups)
        with COUNT.open(encoding='utf-8-sig',newline='') as fp:
            previous=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(fp)]
        people=frozenset(groups['kept'])
        require(len(people)==868 and actual.get('counts')==previous,'Roster mismatch')
        history=[frozenset(groups['profiles']),people]
        history.extend(frozenset(groups[dp.MEASURES[r['measure']-1]]) for r in previous)
        n=len(people)
        e=Entry(dict(n=n,estimate=n,lower=n,upper=n),people)
        forms=dict(fine=[(1,'exact',[e])],coarse=[],summary=[(3,'exact',[e])])
        try:
            accepted=choose(forms,universe,history)
        except SealedFailure as exc:
            if getattr(exc,'code',None)!=12:
                raise
            return dict(source='PANDORA',disclosure='Closed by the installed release rule.')
        require(accepted.get('exact')==[e.fields],'Unmatched count')
    return dict(source='PANDORA',people=n,disclosure='Exact historical census, one count. No new group.')


def wash():
    import pandas as pd
    rows=[]
    h=pd.read_csv(one('hauser-5727351','choices.csv'))
    who='participant number'
    drug=next(f for f in h if f.startswith('drug'))
    rows.append(dict(source='Hauser',**coverage(h,who),parallel=bool(h.groupby(who)[drug].nunique().eq(1).all()),
                     arms=int(h[drug].nunique()),unique=not h.duplicated([who,'block','trial']).any()))
    u=pd.read_csv(one('urai-pupil-uncertainty','2ifc_data_allsj.csv'),
          usecols='subjnr sessionnr blocknr trialnr coherence resp rt correct baseline_pupil decision_pupil feedback_pupil'.split())
    keys=['subjnr','sessionnr','blocknr','trialnr']
    ordered=u.sort_values(keys).drop_duplicates(keys,keep=False)
    ok=ordered.groupby(keys[:-1]).trialnr.diff().eq(1)
    rows.append(dict(source='Urai',**coverage(u,'subjnr'),adjacent=roster(Counter(ordered.loc[ok,'subjnr']))))
    for s in F['WASH'].split()[2:5]:
        x=pd.read_table(one(s,'events.tsv'),usecols='participant_id session task run file_index source_row onset trial_type value'.split(),low_memory=False)
        part=pd.read_table(one(s,'participants.tsv'),usecols=lambda k:k=='participant_id' or k.lower().endswith('_drug'))
        k=['participant_id','session','task','run','file_index']
        x=x.sort_values(k+['source_row'])
        time=pd.to_numeric(x.onset,errors='coerce')
        first=~x.duplicated(k)
        ok=(first|forward(time)) & time.notna() & ~x.duplicated(k+['source_row'],keep=False)
        rows.append(dict(source=s,**coverage(x,'participant_id'),schedule=coverage(part,'participant_id'),
            ascending=bool(ok.all()),run_count=int(first.sum()),trigger_semantics='Requires provider mapping. No response_time.'))
    s=F['WASH'].split()[5]
    x=pd.read_csv(one(s,'data_Figure_5.txt'),sep=r'\s+')
    rows.append(dict(source=s,**coverage(x,'subject')))
    for s in F['WASH'].split()[6:]:
        x=pd.read_csv(one(s,'*.csv'),usecols=['oc_id','date','pill'])
        valid=x.dropna(subset=['oc_id','date']).drop_duplicates(['oc_id','date'])
        rows.append(dict(source=s,**coverage(x,'oc_id'),visits=roster(Counter(valid.oc_id))))
    return rows


def person(d):
    import pandas as pd
    import pyreadstat
    from .week16_bind_person import BFAS,membership
    samples=[pd.read_csv(one('sun-kaufman-smillie-bfas','*'+s+'.csv'),encoding_errors='replace',usecols=BFAS)
             for s in ('Sample1','Sample2','CombinedPOMP')]
    labels=membership(*samples)
    frame=samples[-1].assign(person=range(len(labels)))
    rows=[dict(source='BFAS',**coverage(frame,'person'),cohorts=[len(a) for a in samples[:2]])]
    for s in ['sapa-sd7sve','sapa-gu70ev']:
        fields='RID relstatus marstatus education occPrestige occIncomeEst'.split()
        x=pd.read_csv(one(s,'sapaTemp*.csv'),encoding_errors='replace',low_memory=False,usecols=lambda k:k in fields)
        rows.append(dict(source=s,**coverage(x,'RID'),key_files=len(list((folder(s)/'raw').glob('superKey*.csv')))))
    schemas=Counter()
    all_trials={}
    for p in sorted((folder('twostep-planning-ctfzd')/'raw').glob('session_*.csv')):
        f=pd.read_csv(p,encoding_errors='replace')
        schemas[tuple(f.columns)]+=1
        all_trials[p.stem]=len(f)
    rows.append(dict(source='twostep',variants=len(schemas),fields=sorted(set().union(*schemas)),**roster(all_trials)))
    p=read(one('casino','original/casino.json'))
    rows.append(dict(source='CaSiNo',dialogues=len(p),fields=sorted(p[0]) if isinstance(p,list) else sorted(p)[:0],
                     scope='local roles only'))
    x=pd.read_csv(one('persuasion-for-good','data/FullData/full_info.csv'),usecols=['B2','B3','B4','B6'])
    rows.append(dict(source='Persuasion',**coverage(x,'B3'),dialogues=int(x.B2.nunique())))
    files=sorted(folder('private/midus-m1m2m3-surveys').glob('*.sav'))
    require(len(files)==3,'MIDUS wave missing')
    family={}
    stable=True
    for p in files:
        x,_=pyreadstat.read_sav(str(p),usecols=['M2ID','M2FAMNUM'])
        require(set(x)=={'M2ID','M2FAMNUM'},'Family key unavailable')
        stable &= bool(x.notna().all().all() and x.M2ID.is_unique)
        for k,v in x[["M2ID","M2FAMNUM"]].itertuples(index=False,name=None):
            stable &= family.setdefault(k,v)==v
    rows.append(dict(source='MIDUS',fields=['M2ID','M2FAMNUM'],stable_family=stable,
        disclosure='No releases pending reconstruction of all historical wave sets.'))
    rows.append(pandora(d))
    return rows

def conversations(s,path):
    people=Counter()
    roots=Counter()
    fields=Counter()
    with zipfile.ZipFile(path) as z:
        matches=[k for k in z.namelist() if k.endswith('/utterances.jsonl') and '__MACOSX' not in k]
        if s=='iq2-corpus':
            matches=['iq2_corpus/utterances.jsonl']
        require(len(matches)==1,'Conversation table')
        with z.open(matches[0]) as f:
            for line in f:
                if not line.strip():
                    continue
                obj=json.loads(line)
                speaker=obj.get('speaker',obj.get('user'))
                if isinstance(speaker,dict):
                    speaker=speaker.get('name')
                thread=obj.get('conversation_id',obj.get('root'))
                for name in ('user','speaker','root','conversation_id','reply-to','timestamp','text','meta'):
                    if obj.get(name) is not None:
                        fields[name]+=1
                if speaker:
                    people[str(speaker)]+=1
                if thread is not None:
                    roots[str(thread)]+=1
    return dict(source=s,fields=list(fields),nonmissing=dict(fields),speakers=roster(people),threads=roster(roots))


def companion(family):
    import pandas as pd
    import pyreadstat
    rows=[]
    if family in ('SOCIAL','NONFUNG'):
        path=one('couples-daily-hassles','ESM*.sav')
        x,_=pyreadstat.read_sav(str(path),usecols='couple id trial angr down nerv hassle_a listen speak MOclose'.split())
        x.columns=x.columns.str.lower()
        rows.append(dict(source='Hassles',**coverage(x,'couple')))
        sites=sorted((LOCAL/'week5').glob('*.7z'))
        rows.append(dict(source='Stack Exchange',archives=len(sites),identity='site-local'))
    if family=='NONFUNG':
        p=one('neubauer-need-diary-ewhvs','data study 2.dat')
        x=pd.read_table(p,usecols=['id','day'])
        rows.append(dict(source='Neubauer',**coverage(x,'id')))
        rows.append(conversations('Wiki',LOCAL/'convokit_wiki_corpus/wiki-corpus.zip'))
        months=[LOCAL/f'week5_chess/lichess_db_standard_rated_2017-{m}.pgn.zst' for m in ('05','06')]
        rows.append(dict(source='Lichess',months=sum(int(p.is_file() and p.stat().st_size>0) for p in months),
                         checksum=filehash(LOCAL/'week5_chess/sha256sums.txt'),clock='PGN stream required'))
    if family in ('DERIVE','SOCIAL'):
        for name in ['AMI','ICSI-core']:
            with zipfile.ZipFile(LOCAL/f'week5_laughter/{name}.zip') as z:
                words=[Path(n).name for n in z.namelist() if n.endswith('.words.xml') and '/._' not in n]
            rows.append(dict(source=name,word_files=len(words),rooms=len({v.split('.')[0] for v in words})))
        x=pd.read_csv(one('annomi-full-transcripts','AnnoMI-full.csv'),usecols='transcript_id utterance_id interlocutor main_therapist_behaviour client_talk_type'.split())
        rows.append(dict(source='AnnoMI',**coverage(x,'transcript_id')))
    if family=='SOCIAL':
        for s in ('iq2-corpus','switchboard-corpus','tennis-corpus','change-my-view'):
            rows.append(conversations(s,one(s,'*.zip')))
        for name in ['ESConv','FailedESConv']:
            records=read(one('esconv',name+'.json'))
            rows.append(dict(source=name,dialogs=len(records),fields=sorted(records[0].keys())))
        for i in (1,2):
            p=one('levavi-francy-dyadic-diary',f'study{i}_data.sas7bdat')
            _,m=pyreadstat.read_sas7bdat(str(p),metadataonly=True)
            cols=[k for k in m.column_names if k.lower() in 'couple id diaryday ppr rfneg conflict sexact'.split()]
            x,_=pyreadstat.read_sas7bdat(str(p),usecols=cols)
            x.columns=x.columns.str.lower()
            rows.append(dict(source='Levavi '+str(i),**coverage(x,'couple')))
    if family=='DERIVE':
        for kind in ('Song','Speech'):
            with zipfile.ZipFile(one('ravdess-audio-validation','Audio_'+kind+'*.zip')) as z:
                keys=[Path(n).stem.split('-')[-1] for n in z.namelist() if n.endswith('.wav') and '/._' not in n]
                rows.append(dict(source='RAVDESS '+kind,**roster(Counter(keys))))
        for zipname in ('IDS-corpus-raw.zip','IDS-textGrids.zip'):
            with zipfile.ZipFile(one('hilton-moser-vocalizations',zipname)) as z:
                rows.append(dict(source='Hilton '+zipname,members=sum(not n.is_dir() and not n.filename.startswith('__MACOSX') for n in z.infolist())))
        for s in ('emo-film-fmri-nonimages','emo-film-annotations'):
            x=pd.read_table(one(s,'participants.tsv'),usecols=['participant_id'])
            rows.append(dict(source=s,**coverage(x,'participant_id')))
        import pyarrow.parquet as pq
        p=w.RAW.parent/'theory-days-20261106/intake/output/go_emotions.parquet'
        x=pq.read_table(p,columns=['id','rater_id','example_very_unclear'],use_threads=False).to_pandas(use_threads=False)
        rows.append(dict(source='GoEmotions',**coverage(x,'rater_id')))
    return rows


def assemble(u,d,token,replay=False):
    family=u[4:].split('-')[0]
    def cell(name,maker):
        path=d/('cell-'+name+'.json')
        if not replay:
            out=maker()
            freeze(path,dict(token=token,payload=out,sha256=digest(out)))
        rec=read(path)
        require(rec['token']==token and rec['sha256']==digest(rec['payload']),'Stale binding')
        return rec['payload']
    rows=[]
    if family=='BIND':
        review=read(w.STATE/'reviews'/read(d/'START.json')['review']['review'])
        rows=cell('inventory',lambda:[dict(source=k,source_sha256=review['pins'][str((folder(k)/'SOURCE.json').resolve())],
           custody='workstation only' if k.startswith('private/') else 'open') for k in ALL] +
           [dict(source=x,source_sha256=review['pins'][str((LOCAL/x).resolve())]) for x in inventory(u)[1]])
        meta=cell('registration',lambda:dict(start=read(w.STATE/'T0.json'),gear=read(d/'START.json')['gear'],
            review=filehash(w.PREFLIGHT),pins=digest(review['pins']),sources=len(review['pins'])))
    else:
        meta={}
        for s in inventory(u)[0]:
            if s.startswith('openesm-'):
                rows.append(cell(s,lambda:diary(s)))
        if family in ('DERIVE','SOCIAL','PERSON'):
            rows.extend(cell('sides',seamless))
            rows.append(cell('survey',candor))
        if family=='PERSON':
            rows.extend(cell('person',lambda:person(d)))
        elif family=='WASH':
            rows.extend(cell('wash',wash))
        else:
            rows.extend(cell('companion',lambda:companion(family)))
    return dict(unit=u,sample=len(rows),rows=rows,registration=meta,
                limit='Structural checks only. Public figures require distinct-person and disclosure review. No outcome comparison.')
