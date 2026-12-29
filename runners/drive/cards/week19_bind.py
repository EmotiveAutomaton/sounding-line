"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import csv
import gzip
import zipfile
from pathlib import Path
from collections import Counter
import numpy as np
import pandas as pd
from .week19_run import R,REPO,LOCAL,paths,need,now,sha,read,atomic,freeze
from . import week18_disclosure as gate,week7_answered_v1 as clock
FILES=['week19_run.py','week18_disclosure.py','week7_answered_v1.py',
       '../sealed/r48_forms.py','../sealed/week6-sm-science/independent_release.py']
PEAK=3
HUMAN=False
ARMS=list(dict.fromkeys(x for u in R['order'] for x in R['roster']['W19-'+u]))
ASPECTS='comp polite industry order assert enthus intel open volatile withdraw'.split()
LIFE='occPrestige occIncomeEst education jobstatus relstatus marstatus exer smoke'.split()
T='compassion politeness industriousness orderliness assertiveness enthusiasm intellect openness volatility withdrawal'.split()
BAND='enthus assert withdraw volatil indust order compass polite open intel'.split()
R48='_handoffs/repo-requests/DC-20261226-R48/'
def path(rel):
    return paths.under(paths.root(),rel)

def manifests(k):
    folder=R['sources'][k]+('/v2' if k=='a2' else '')
    result=[folder+'/SOURCE.json']
    if k!='ac':result.append(folder+'/SCHEMA.json')
    if k=='a1':result += [R48+'W18-ROOMS-2/'+w+'.json' for w in ('READY','MANIFEST','SCHEMA')]
    if k=='a2':result += [R48+'W18-CURATOR-CORRECTIONS/EMOGATOR_PARITY.bin']
    return result

def review(args):
    need(args and len(set(args))==len(args) and set(args)<=set(ARMS+['cmv','esconv','c3b']),'Source scope')
    return {k:{p:sha(path(p)) if path(p).is_file() else None for p in manifests(k)} for k in args}

def files(k):
    source=read(path(manifests(k)[0]))
    need(k=='ac' or source['status']=='held','Unverified source')
    return source['local_files']

def selected(k):
    rows=files(k)
    if k=='ami':
        rows=read(path(manifests(k)[0]))['repository_files']
        return [dict(path=e['repository_path'],repo=True,bytes=e['bytes'],sha256=e['sha256']) for e in rows
                if Path(e['repository_path']).name in ('AMI.zip','ICSI-core.zip','ICSI-plus.zip')]
    keep={'sd':('superKey696.csv','sapaTempData','demographic codes.txt'),
          'candor':('no_media.zip',),'c2b':('selfw','peerw'),'c2c':('data.csv',),
          'a2':('features_v2_spectral16.csv',),'a1':('games_clock_termination_summary.parquet',),
          'atus':('wbact',),'c4':('situated_',),'crema':('finishedResponses.csv','tabulatedVotes.csv'),
          'c2':('Selection_Study_',),'0056':('0056_ryvkina_ts.tsv',),'0057':('0057_ryvkina_ts.tsv',)}
    return [dict(path=e['path'],sha256=e['sha256'],bytes=e['bytes']) for e in rows
            if k not in keep or Path(e['path']).name.startswith(keep[k])]

def pinned(e):
    if e.get('repo'):
        p=(REPO/e['path']).resolve()
        need(p.is_relative_to((REPO/'corpora/store/external/week5_laughter').resolve()),'Repo root')
    else:p=path(e['path'])
    need(p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],'File digest')
    return p

def one(k,prefix=None):
    e,=[t for t in selected(k) if prefix is None or Path(t['path']).name.startswith(prefix)]
    return pinned(e)

def require_fields(got,keys):
    need(set(keys)<=set(got),'Required fields absent')

def sd_key(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    items=[]; signs=[]
    for name in ASPECTS:
        pairs=[(row[''],float(row['BFAS'+name])) for row in rows if float(row['BFAS'+name] or 0)!=0]
        need(len(pairs)==10 and {s for _,s in pairs}=={-1,1},'SD7SVE key')
        items.extend(k for k,_ in pairs); signs.extend(s for _,s in pairs)
    need(len(set(items))==100 and all(k.startswith('q_') for k in items),'Key coverage')
    return items,np.array(signs).reshape(5,20)

def history_witness(p):
    # A single small intersection is a monotone certificate of failure.
    # Recreate actual Week 9 day and Week 16 routing sets without any target.
    frame=pd.read_table(p,usecols=['id','interaction'],dtype={'id':str})
    old=pd.read_table(p,usecols=list(clock.CLOCKS),dtype={'id':str})
    need(frame.id.equals(old.id),'Clock identity')
    universe=set(frame.id.unique())
    routing=set(frame.id[frame.interaction.eq(1)])&set(frame.id[frame.interaction.eq(2)])
    valid,_=clock.chronology(old,include_validity=True)
    raw=old.loc[valid.index[valid.valid_clock]].copy()
    days=pd.to_numeric(raw.day,errors='raise').groupby(raw.id).nunique()
    earlier=set(days[days>=21].index)
    need(len(universe)==2272 and len(routing)==1678 and len(earlier)==193 and raw.id.nunique()==2203,'Historical sets')
    accepted=gate.strict(universe,[routing,earlier],[universe])
    independent=all(n>=11 for n in Counter((i in routing,i in earlier) for i in universe).values())
    need(accepted==independent,'Intersection check')
    return 'additional history required' if accepted else 'prior atom below 11'

def header(p):
    opener=gzip.open if p.name.endswith('.gz') else open
    sep='\t' if p.suffix in ('.tsv','.dat') else ','
    with opener(p,'rt',encoding='utf-8-sig',errors='strict',newline='') as f:
        return next(csv.reader(f,delimiter=sep))

def inspect(k,entries):
    paths0=[pinned(e) for e in entries]
    need(paths0,'No approved members')
    hd={p.name:header(p) for p in paths0 if p.suffix in ('.tsv','.csv','.dat') or p.name.endswith('.csv.gz')}
    columns=set().union(*hd.values())
    status={}
    def fields(names):require_fields(columns,names.split())
    if k=='sd':
        items,sgn=sd_key(one('sd','superKey696'))
        require_fields(columns,items+LIFE+['RID','gender','age'])
        status['keys']=len(items)
    if k=='sun':
        require_fields(hd['AspectsWB_5_CombinedPOMP.csv'],BAND+['MAS_POMP','PUR_POMP','M_POMP','REL_POMP','R_POMP'])
        need('Gender' in hd['AspectsWB_1_Sample1.csv'] and 'gender' in hd['AspectsWB_2_Sample2.csv'],'Gender schema')
    if k in ('c2','c2b'):
        need(len(hd)==(2 if k=='c2' else 8),'Cohort coverage')
        for key,hdr in hd.items():
            require_fields(hdr,['bfas_'+('opennessaspect' if k=='c2b' and x=='openness' else x) for x in T])
            if k=='c2':require_fields(hdr,['curiosity_i','curiosity_d','benefit','pragmatic','barriers'])
            else:require_fields(hdr,['ID']+(['PeerID'] if key.startswith('peer') else ['epsi_coherence','epsi_confusion']))
    if k=='c2c':
        need(len(hd)==1 and all(any(f.startswith(z) for f in columns) for z in ('SR_global_','IR_global_'))
            and all(any(z in f for f in columns) for z in ('_SMT','_SI2','_ST')),'Behavior coverage')
    if k=='bw':
        need(len(hd)==8,'Waves')
        for i in range(1,8):
            require_fields(hd[f'followup{i} deidentified.csv'],['ID']+['str.satis_'+str(j+1) for j in range(6)]
                +['emotions.daily_'+str(j+1) for j in range(18)])
        need(sha(one(k,'question'))==read(path(manifests(k)[1]))['dictionary_sha256'],'Dictionary')
    if k=='0057':status['authorization']=history_witness(paths0[0])
    if k=='0056':status['authorization']='paired audit requires both histories'
    if k=='c1':fields('subject_id session_id run_id trial_id drug pupil_raw sr_mapping prev_choice prev_correct choice rt strength')
    if k=='c1b':
        fields('condition_file record_key event_ordinal episodeCount SPE_subject RPE_subject eye_slot sample_rate_hz offset0 sample_count series')
        import numpy as np
        need(len(np.load(one(k,'pupil_samples'),mmap_mode='r',allow_pickle=False).shape)==1,'Pupil shape')
    if k=='urai':fields('subjnr sessionnr blocknr trialnr coherence rt resp correct baseline_pupil decision_pupil feedback_pupil')
    if k=='0063':fields('id day beep happy satisfied cheerful tired down anxious chose_doing feels_like_obligation good_at_this social_company part_of_company appreciated goal_pursuit inspired')
    if k=='0075':fields('id needs_competence_satisfied needs_relatedness_satisfied needs_autonomy_satisfied affective_valence life_satisfaction')
    if k=='ew':fields('id day com_sat_1_dd rel_sat_1_dd aut_sat_1_dd swls1 swls5 pa1 pa5')
    if k=='crema':fields('clipName respEmo queryType fileName')
    if k=='el':fields('id Pride Ofense Anger')
    if k=='c4':
        sc=read(path(manifests(k)[1]))['schema']
        for table,need0 in [('turns','game_key event_key emitter turn_ordinal resources'),('outgoing','game_key event_key addressee dialogue_num surface_act')]:
            require_fields(sc['situated_'+table+'.jsonl.gz']['columns'],need0.split())
    if k=='c3':
        table=pd.read_csv(one(k,'wav_manifest'))
        key=table.in_core_set.astype(str).str.lower().isin(['1','true'])
        rows=table.drop_duplicates('sha256')
        schema=read(path(manifests(k)[1]))['schema']
        need(key.sum()==schema['core_subset']==schema['full_core_duplicates_matched_sha256']==480 and
             len(table)==len(rows)==schema['records']==1085,'Core duplication')
        with zipfile.ZipFile(one(k,'waveforms')) as z:
            need(set(rows.member)<=set(z.namelist()),'WAV lookup')
            from hashlib import sha256
            for row in rows.itertuples():
                need(sha256(z.read(row.member)).hexdigest()==row.sha256,'Member digest')
        need(len(rows)==rows.sha256.nunique()==1085 and rows.speaker_token.nunique()==11,'Core speaker support')
    if k=='a2':
        fields('speaker_token category_code repetition')
        bits=path(manifests(k)[2])
        need(sha(bits)=='1438c6e7a5d28e30293a913e8c8dfed28da4e857933707f87085f211b787a294','Parity pointer')
        table=pd.read_csv(paths0[0],usecols=['speaker_token'],dtype=str)
        table['side']=list(bits.read_bytes())
        need(len(table)==32090 and table.groupby('speaker_token').side.nunique().max()==1 and
             table.drop_duplicates().groupby('side').size().tolist()==[178,179],'Speaker nesting')
    if k in ('a1','ac'):
        import pyarrow.parquet as pq
        pf=pq.ParquetFile(paths0[0])
        if k=='a1':
            need(pf.metadata.num_rows==89288421,'Game rows')
            require_fields(pf.schema.names,'game_idx final_clk_white_s final_clk_black_s UTCDate UTCTime player_white_hash player_black_hash n_plies inc_seconds base_seconds'.split())
        else:need(pf.metadata.num_rows>0,'Prosody')
    if k in ('atus','who','ami','candor'):
        for t in paths0:
            with zipfile.ZipFile(t) as z:
                need(bool(z.namelist()),'Container')
                if k=='candor':
                    require_fields([Path(j).name for j in z.namelist()],['survey.csv','audio_video_features.csv','transcript_backbiter.csv'])
    if k=='stack':need(len(paths0)==5,'Sites')
    return dict(stage='inventory',verified=True,files=len(paths0),headers=len(hd),**status)

def fixture():
    u=set(range(44))
    need(gate.strict(u,[],[u]) and not gate.strict(u,[set(range(22)),set(range(21,43))],[u]),'Floor')
    try:require_fields(['A'],['B'])
    except ValueError:return True
    return False

def execute(d,rec):
    final={}
    for k in rec['args']:
        atomic(d/'STEP.json',dict(source=k,at=now(),done=len(final)))
        try:
            need(all(rec['parameters'][k].values()),'Missing source document')
            entries=selected(k)
            val=inspect(k,entries)
            final[k]=dict(**val,hashes=[e['sha256'] for e in entries])
        except Exception as exc:
            import traceback
            traceback.print_exc()
            final[k]=dict(verified=False,error=type(exc).__name__)
        freeze(d/('bind-'+k+'.json'),final[k])
    return dict(sources=final,human_fold=False,release=False)
