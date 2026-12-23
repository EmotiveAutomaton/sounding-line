"""Week 16 roster, immutable terminal checks and screened R48 projections."""
import csv,io,json,sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from . import r48_reports as rr
from .week11_reports import field, save
from . import week16_index as index
from . import week16_pairs
from runners.drive.cards import week16 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import filehash,read,now,freeze,atomic,REPO

RETURN=rr.EXCHANGE/'WEEK16_RETURN.md'
KEY='REPAIR-bind-pairs'
NAMES={
'BIND':'Which source inventories can be pinned for this commission?',
'SPEECH-bind':'Which annotated speech sides have matching metadata and audio records?',
'WASH-bind':'Can the clinical states and randomized films be identified before comparing outcomes?',
'PERSON-bind':'Can the two original samples be reconstructed and Meaning measured directly?',
'ROOM-bind':'Are private starting choices available separately from the later discussion?',
'REPAIR-bind':'Which conversation pairs, original threads and donation dialogues can be linked?'}
NOTES={
'BIND':'The catalogue pins each provider manifest or local inventory before any contrast.',
'SPEECH-bind':'Join the annotation, transcript, voice activity and audio manifests by file key. Group sessions connected by a repeat speaker before splitting.',
'WASH-bind':'Use only stable states from the clinical codebook. Verify the film condition against the SPSS labels and source syntax. Require all six assays for the interaction.',
'PERSON-bind':'Validate sample membership against both source files. Verify the Purpose and Meaning scales independently. Day-level pleasantness cannot stand for Meaning.',
'ROOM-bind':'Count submitted choices and documented baseline records separately. A tracker that incorporates later messages cannot serve as a private prior.',
'REPAIR-bind':'Use reciprocal conversation links, original post roots and the dialogue plus role key. Skip archive resource forks.'}
TERMS={
'BIND':'Inventory of source receipts only. Each source retains its own terms.',
'SPEECH-bind':'Seamless Interaction under CC BY-NC 4.0 and GoEmotions under Apache 2.0. No audio, comments or names are released.',
'WASH-bind':'Habets diary under CC0 and the Schultheiss, Wirth and Stanton supplement for local tests only. No redistribution.',
'PERSON-bind':'Sun, Kaufman and Smillie BFAS and the HCP Young Adult open behavioral release. HCP terms remain in force for derived group results. No row release.',
'ROOM-bind':'DeliData ConvoKit edition under CC BY 4.0. No conversation text is released.',
'REPAIR-bind':'Conversations Gone Awry, ChangeMyView and Persuasion for Good under the archived research terms. No quotations or user identifiers.'}


def verify_speech_recovery(d,review,token):
    """Check inherited cells against the original bytes pinned by this retry."""
    old=w.RAW/'W16-SPEECH-3-cal'
    manifest=w.STATE/'recovery'/'SPEECH-3-cal'/'prefix.json'
    meta=read(d/'RECOVERY.json')
    require(meta['token']==token and meta['manifest']==filehash(manifest)==review['pins'][str(manifest.resolve())],
            'Unverified recovery manifest')
    original=read(manifest)
    require(meta['original']==original['failed']==filehash(old/'FAILED.json') and
            original['cost']==filehash(old/'COST.json') and
            original['token']==read(old/'FAILED.json')['review'],'Changed failed attempt')
    require(meta['reused']==meta['first_new']==97 and meta['probes_repeated']==3 and
            set(original['prefix'])=={f'cell-{i:04d}.json' for i in range(-3,97)} and
            set(read(d/'CHECKS.json')['files'])=={f'cell-{i:04d}.json' for i in range(-3,200)},
            'Incomplete SPEECH recovery')
    for name,h in original['prefix'].items():
        require(filehash(old/name)==h==review['pins'][str((old/name).resolve())],
                'Original SPEECH checkpoint changed')
        first,second=read(old/name),read(d/name)
        require(first['token']==original['token'] and second['token']==token and
                first['i']==second['i'] and first['result']==second['result'] and
                first['checksum']==second['checksum'],'Disagreement with original checkpoint')


def verified(u):
    d=w.completed(u)
    c=read(d/'COMPLETE.json')
    item=read(d/'RESERVATION.json')['review']
    f=w.STATE/'reviews'/item['review']
    require(filehash(f)==c['review']==item['hash'] and read(f)['attempt']==d.name,'Study review')
    require(filehash(d/'EXECUTE_JOB_USAGE.json')==read(d/'COST.json')['usage_sha256'] and
            read(d/'COST.json')['reservation_sha256']==filehash(d/'RESERVATION.json'),'Cost integrity')
    require(all(n==1 for _,n in read(d/'THREADS.json')['pools']),'Thread policy')
    if u=='SPEECH-3-cal' and d.name!='W16-SPEECH-3-cal':
        verify_speech_recovery(d,read(f),c['review'])
    return dict(completed=c['at'],terminal_sha256=filehash(d/'COMPLETE.json'),review=c['review'],
                cpu_seconds=read(d/'COST.json')['cpu_seconds'],data=read(d/'RESULT.json'))


def projection(u,rec):
    j=rec['data']
    if u=='BIND':
        return [field('Unique source catalogues',j['sample'],j['sample'],kind='support',unit='catalogues')]+[
            field(r['family']+' sources',r['manifests'],r['manifests'],kind='support',unit='catalogues') for r in j['rows']]
    # Restrict person counts to documented unique ID keys and paired observations.
    # Do not disclose partial coverage of a small stratum by subtraction.
    keep={
     'PERSON-bind':['BFAS.sample1','BFAS.sample2','HCP.complete','0057.social_complete','0057.task_complete','0076.interaction_meaningful'],
     'WASH-bind':['0014.parkinson_onoff','film.complete1','film.complete2','film.complete3','face.rating','disgust.rating','0017.coffee'],
     'ROOM-bind':['deli.conversation_id','deli.members_3_to_5','deli.all_submit','gap.conversation_id'],
     'SPEECH-bind':['1P-IS.speakers','3P-IS.speakers','RAVDESS.actors','GoEmotions.rater_id','film.participant_id'],
     'REPAIR-bind':['awry.usable_pairs','change.root','persuasion.joined']}
    out=[]
    ix={x['field']:x for x in j['rows']}
    for name in keep[u]:
        x=ix[name]
        if x['groups']<11:
            continue
        unit=('rooms' if u=='ROOM-bind' else 'pairs' if name=='awry.usable_pairs'
              else 'threads' if name=='change.root' else 'dialogues' if name=='persuasion.joined' else 'people')
        out.append(field(name,x['groups'],x['groups'],kind='support',unit=unit,obs=x['observations']))
    if u=='SPEECH-bind':
        for key in ['1P-IS','3P-IS']:
            if ix[key+'.speakers']['groups']>=11:
                out.append(field(key+' matched sides',ix[key+'.joined']['observations'],ix[key+'.speakers']['groups'],kind='support'))
    require(out,'No admissible projection')
    return out


def publish_local(u,rec):
    key='W16-'+u
    tables=projection(u,rec)
    cl='S' if u=='PERSON-bind' else 'P'
    if cl=='S':
        require(all(int(r['size'])>=11 and r['unit']=='people' for r in tables),'Suppression')
    data=rec['data']
    basis='Source qualification only. No lead has been scored.'
    if u=='WASH-bind':
        require(data['identified'],'Review the private SPSS dictionary before filing')
        if next(x['groups'] for x in data['rows'] if x['field']=='0014.five_both')<12:
            basis='The stable state comparison does not meet its patient support rule. Its protected position stays in the family.'
    if u=='ROOM-bind' and not data['solo_documented']:
        basis='The private starting choices are not documented separately. A later public solution cannot replace them.'
    spec=dict(week=16,question=NAMES[u],short=NAMES[u],record=(w.PUB/(u+'.json')).relative_to(REPO).as_posix(),
              prediction='The source must preserve the registered fields and independent units before scoring.',
              source=TERMS[u],sample='See the eligible counts below.',method=NOTES[u],
              verdict='description',basis=basis+' Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure is limited to structure. These counts give neither Art nor the engine a new prediction.',
              limit=data['limit'],headline=tables[0]['quantity'],status='Aggregate release',
              withheld='Withhold individual data, small cells, group keys and unpublished private structure. Release only checked counts meeting the distinct-person rule.')
    spec['class']=cl
    buf=io.StringIO()
    wr=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    wr.writeheader()
    wr.writerows(tables)
    target=rr.OUT/(key+'.csv')
    b=buf.getvalue().encode()
    if target.exists():
        require(target.read_bytes()==b,'Do not change a filed table without review')
    else:
        target.write_bytes(b)
    if cl=='S':
        locks=read(rr.SEALED)
        require(locks.get(key,filehash(target))==filehash(target),'Sealed table changed')
        locks[key]=filehash(target)
        save(rr.SEALED,locks)
    save(REPO/spec['record'],dict(scope='support',**{k:v for k,v in rec.items() if k!='data'},
         aggregate=tables,table_sha256=filehash(target)))
    specs=read(rr.SPECS)
    specs[key]=spec
    save(rr.SPECS,specs)


def eligible_ranks(cells):
    """Keep the planted recovery counts separate from the overcall screen."""
    from runners.drive.cards.week16_channel_rank import eligible
    return eligible(cells)


def register_bank(u,rec):
    key='W16-'+u
    j=rec['data']
    rows=[]
    for cell in j['rows']:
        require(cell['panels']==200 and 0<=cell['calls']<=200,'Incomplete bank')
        rows.append(field(cell['arm']+' detections',cell['calls'],cell['panels'],kind='control',unit='panels'))
        rows.append(field(cell['arm']+' mean statistic',format(cell['mean'],'.8g'),cell['panels'],kind='control',unit='panels'))
        if cell['limit'] is not None:
            rows.append(field(cell['arm']+' maximum allowed',cell['limit'],cell['panels'],kind='control',unit='panels'))
    if u=='SPEECH-2-cal':
        allowed=eligible_ranks(j['rows'])
        for method,ok in allowed.items():
            rows.append(field(method+' eligible',int(ok),200,kind='control',unit='panels'))
    target=rr.OUT/(key+'.csv')
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if target.exists():
        require(target.read_bytes()==buf.getvalue().encode(),'Changed bank')
    else:
        target.write_bytes(buf.getvalue().encode())
    design=w.DESIGN/'CALIBRATION.md'
    smin=j['first_recovered']
    basis=('The calibration cleared its registered screens.' if j['qualified'] else
           'At least one calibration screen failed. Hold the dependent interpretation.')
    if u=='SPEECH-2-cal':
        names=', '.join(m for m,ok in allowed.items() if ok) or 'none'
        basis=('Eligible estimators on the null screens include '+names+'. '
               'Each planted count measures accuracy within two coordinates of the true dimension. '
               'The four dimensions are separate cases. They do not form a dose ladder.')
    elif any(c['limit'] is None for c in j['rows']):
        basis+=' '+('The first dose reaching the recovery mark was '+smin+'.' if smin else
                    'None of the planted doses reached the recovery mark.')
    opened=any(allowed.values()) if u=='SPEECH-2-cal' else j['qualified']
    basis+=' Pursuit '+('OPENED' if opened else 'STALLED')+'. Warrant DESCRIPTIVE ONLY. Exposure is limited to control panels. This checks a measurement before its use in Art or ToMpathy.'
    short={'REPAIR-1-cal':'Does reply repair falsely improve prediction under a label shuffle?',
           'PERSON-2-cal':'Can floor censoring turn level shifts into apparent slope changes?',
           'SPEECH-3-cal':'Can reporting error create false anxiety components?',
           'SPEECH-2-cal':'Which rank estimators overcall smooth clouds?'}.get(u,j['question'])
    require(len(short.split())<=15,'Shorten the digest question')
    spec=dict(week=16,question=j['question'],short=short,record=(w.PUB/(u+'.json')).relative_to(REPO).as_posix(),
              prediction='A null must stay within its false-call allowance. Test dose recovery where registered.',
              source='[Calibration registration](../../design/stage-15/week16/CALIBRATION.md). Local controls only.',
              sample='Each arm has its own complete panel set. Timing probes are excluded.',method=j['method'],
              verdict='calibration',basis=basis,limit=j['limit'],headline=rows[0]['quantity'],status='Aggregate release',
              withheld='No human outcome contrast, private key or panel-level data is released.')
    spec['class']='P'
    if u=='SPEECH-3-cal' and (w.RAW/'W16-SPEECH-3-cal'/'FAILED.json').exists():
        spec['method']+=' [Numerical recovery and checkpoint checks](../../design/stage-15/week16/SPEECH_3_RECOVERY.md).'
    if u=='SPEECH-2-cal':
        j=dict(j,first_recovered=None,eligible_estimators=allowed)
    save(REPO/spec['record'],dict(scope='synthetic',**{k:v for k,v in rec.items() if k!='data'},
         aggregate=j,table_sha256=filehash(target),protocol=filehash(design)))
    specs=read(rr.SPECS)
    specs[key]=spec
    save(rr.SPECS,specs)


def bayer_projection(rec):
    """Only paired population summaries from the registered diary."""
    from runners.drive.cards.week16_person_0076 import LABELS, TITLES, GAPS
    import math
    raw=rec['data']
    require(raw['overlap']==0 and min(raw['sample'],raw['focus'])>=11,'Unexpected diary support')
    controls=[ref+' null · '+gap for ref in ('Smooth','Correlated error') for gap in GAPS]
    expected=[]
    def add(prefix,change=False):
        full=TITLES+['Net sign against pleasantness','Net sign against playfulness']
        expected.extend((prefix+' · '+q,'control' if q in controls else 'descriptive',change)
                        for q in GAPS+([] if change else full)+controls)
    add('All sizes')
    for k,label in LABELS.items():
        add('Others '+label)
        if k!=1:
            add('Change from 1 to '+label,True)
    require(len(raw['rows'])==len(expected),'Incomplete Bayer comparison')
    out=[]
    for row,(name,kind,change) in zip(raw['rows'],expected):
        n,obs=row['people'],row['obs']
        require(row['name']==name and row['kind']==kind and type(n)==int and 11<=n<=raw['sample']
                and ((change and obs is None) or (not change and type(obs)==int and obs>=n))
                and all(math.isfinite(row[k]) for k in ('low','high','point'))
                and row['low']<=row['high'],'Invalid Bayer projection')
        out.append(field(name,row['point'],n,row['low'],row['high'],kind,obs=obs or ''))
    require(out[0]['size']==raw['sample'] and out[0]['observations']==raw['occasions'],
            'Different complete diary support')
    out.append(field('Separate activity focus sample',raw['focus'],raw['focus'],kind='support'))
    return out


def register_bayer(rec):
    rows=bayer_projection(rec)
    spec=dict(week=16,question='How do meaningful, pleasant and playful ratings differ with the number of other people present?',
        short='Do meaningful, pleasant and playful ratings differ across group sizes?',
        prediction='Describe both directions of each paired difference. No category or direction was selected.',
        source='Bayer, [openESM 0076, version 1.0.0](https://doi.org/10.5281/zenodo.22911022), CC BY 4.0.',
        sample=f"{rows[0]['size']} people rated {rows[0]['observations']:,} interactions on all three items. "
               f"The {rows[-1]['size']} people who answered the activity focus question were a separate group.",
        method='Average five-point ratings within each person, then give people equal weight. '
               'Others counts the people besides the respondent. Changes compare each larger category with one other '
               'person in the same respondents. Net sign is the fraction rated higher minus the fraction rated lower. '
               'Brackets give pointwise 95% intervals from 2,000 paired resamples of people. Control rows give means '
               'and central ranges from 200 Gaussian panels with matched covariance or error correlation −0.10. '
               '[Design and coding](../../design/stage-15/week16/PERSON_0076.md).',
        verdict='description',basis='Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure covers concurrent ratings. '
            'Art and ToMpathy should keep the direct Meaning question separate from pleasantness and playfulness. '
            'The focus comparison lacks paired observations.',
        limit=rec['data']['limit'],status='Aggregate release',
        withheld='Only group summaries appear. No diary entry or individual profile is released.')
    spec['class']='P'
    week16_pairs.save_projection('PERSON-0076',rec,spec,rows,'description',
        dict(holm=verified(w.HOLM)['terminal_sha256'],protocol=filehash(w.DESIGN/'PERSON_0076.md')))


def seamless_projection(rec):
    """Accept only the fixed three speaker-level contrasts and their specified checks."""
    import math
    from runners.drive.cards.week16_person_seamless import SUPPORT,TARGETS
    raw=rec['data']
    require(raw['sample']==2347 and raw['rotations']==200 and len(raw['rows'])==12,'Dyad coverage')
    out=[]
    for i,target in enumerate(TARGETS):
        people,sides,groups,_=SUPPORT[i]
        block=raw['rows'][4*i:4*i+4]
        require(block[0]['point']==block[1]['point'],'Unpaired speaker estimates')
        for r,(key,label) in zip(block,[('component','component interval'),('speaker','speaker interval'),
                ('smooth','smooth null'),('error','correlated error null')]):
            control=key in ('smooth','error')
            require(r['target']==target and r['kind']==key and r['draws']==(200 if control else 2000)
                    and r['people']==people>=11 and r['sides']==sides and r['groups']==groups>=11
                    and all(type(r[k]) in (int,float) and math.isfinite(r[k]) for k in ['point','low','high'])
                    and r['low']<=r['high'],'Unverified dyad summary')
            out.append(field(target+' · '+label,r['point'],people,r['low'],r['high'],
                             'control' if control else 'descriptive',obs=sides))
    return out


def register_seamless(rec):
    rows=seamless_projection(rec)
    spec=dict(week=16,question='Do five personality scores help predict prompt exposure or first-party wording in held conversations?',
        short='Do trait profiles help predict prompt exposure or response wording?',
        prediction='Describe all three gains. Keep task framing separate from the language of the response.',
        source='[Seamless Interaction](https://github.com/facebookresearch/seamless_interaction), '
               '[first-party annotations](https://huggingface.co/datasets/facebook/seamless-interaction), CC BY-NC 4.0.',
        sample='Of 4,284 participant records, 2,347 contain numeric values on all five traits and 2,280 match conversation sides. '
               'The other records in the original inventory contained the explicit nondisclosure marker. '
               'The table counts speakers and conversation sides for each comparison.',
        method='For each held speaker, compare the average distribution of training speakers with one weighted by '
               'five-trait similarity. Keep partners and returning speakers together. Gains average each person equally, '
               'in nats per assigned prompt code (ipc_a or ipc_b) or per first-party word (1P-IS). '
               'Intervals use 2,000 paired draws of connected groups and separately of speakers. '
               'Control rows show means and central ranges from 200 panels of independent Gaussian traits with '
               'matched covariance or pairwise correlation −0.10. [Design and coding](../../design/stage-15/week16/PERSON_SEAMLESS.md).',
        verdict='description',basis='Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure concerns assigned prompts. '
               'Art and ToMpathy cannot use these role codes as personal Status or Belonging ratings. '
               'Rotating all five axes preserves the distance used here.',
        limit=rec['data']['limit'],status='Aggregate release',
        withheld='Only population summaries are reported. No words, role assignments, identifiers or individual scores are released.')
    spec['class']='P'
    week16_pairs.save_projection('PERSON-seamless',rec,spec,rows,'description',
        dict(holm=verified(w.HOLM)['terminal_sha256'],protocol=filehash(w.DESIGN/'PERSON_SEAMLESS.md')))


def speech_rank_projection(raw):
    """Project only known directions and supported aggregate rows, never keys or predictions."""
    import math
    from runners.drive.cards import week16_speech_2 as s
    methods=raw['methods']
    require(methods=={m:m=='canonical views' for m in s.ch.rank.METHODS}
            and raw['retain'] is False,'Eligibility changed')
    extra=raw['additional']
    counts=extra['counts']
    require(raw['sample']==extra['panels']==200 and set(counts)=={f'{t} K{k}' for t in
            ['planted',*s.ch.calibration.WORLDS] for k in s.ch.calibration.K} and
            all(type(v)==int and 0<=v<=200 for v in counts.values()),'Incomplete control table')
    require(extra['passed'] is all(v==0 for k,v in counts.items() if not k.startswith('planted ')),
            'Inconsistent rank screen')
    rows=[]
    names=('Acted speech, Kids','Acted speech, Dogs','Adult-directed to infant-directed',
           'Infant-directed to adult-directed','Conversation words to voice','Conversation voice to words')
    sizes=[(24,720,24)]*2+[(404,808,404)]*2+[(96,447,20)]*2
    cov=raw['coverage']
    if extra['passed']:
        require([r['direction'] for r in raw['rows']]==list(s.DIRECTIONS),'Incomplete comparison matrix')
        for label,r,layout in zip(names,raw['rows'],sizes):
            n,size,groups=layout
            require((r['people'],r['observations'],r['groups'])==layout and min(n,groups)>=11,
                    'Invalid contributor or cluster support')
            width=r['acoustic_columns']
            require((width in (6,8) if groups!=20 else 6<=width<=16 and width==len(cov['natural_columns'])),
                    'Invalid acoustic coverage')
            if 'held' in r:
                require(groups==20 and r['held']=='Constant training target' and 'rank2' not in r,
                        'Undocumented direction hold')
                rows.append(field(label+' · constant training target, people only',n,n,kind='support',obs=size))
                continue
            supported=r['supported']
            selected=r['selected']
            require(2 in supported and selected and all(lst==sorted(set(lst)) and
                    set(lst)<=set(s.ch.rank.GRID) and max(lst)<=min(width,5 if groups==24 else width)
                    for lst in [supported,selected]),'Unregistered rank')
            gain=r['rank2']
            require(all(type(gain[k]) in (int,float) and math.isfinite(gain[k]) for k in ('point','lo','hi'))
                    and gain['lo']<=gain['hi'],'Invalid paired gain')
            rows.append(field(label+' · gain over rank two',gain['point'],n,gain['lo'],gain['hi'],obs=size))
            rows.append(field(label+' · acoustic columns',width,n,kind='support',obs=size))
            for quantity,values in [('common ranks',supported),('selected ranks',selected)]:
                for j,value in enumerate(values,1):
                    rows.append(field(label+f' · {quantity}, entry {j}',value,n,kind='support',obs=size))
    else:
        require(raw['rows']==[dict(held='Failed the added intercept calibration')],'Unexpected empirical output')
    for key in sorted(counts):
        rule=' recoveries' if key.startswith('planted ') else ' overshoots'
        rows.append(field('Centered prediction · '+key+rule,counts[key],200,kind='control',unit='panels'))
    require(cov['film']==dict(films=14,people=44,components=1) and cov['CoAuthor']==dict(files=1447),
            'Inventory changed')
    rows.append(field('Emo-FilM · connected film groups',1,44,kind='support',obs=14))
    for k,n,items,records in [('GoEmotions',82,58011,211225),('enISEAR',34,1001,5005),('deISEAR',17,1001,5005)]:
        require(cov[k]==dict(items=items,people=n,records=records),'Changed rater inventory')
        rows.append(field(k+' · items',items,n,kind='support',obs=records))
    rows.append(field('CoAuthor · log inventory',1447,1447,kind='support',unit='files'))
    return rows


def register_speech_rank(rec):
    rows=speech_rank_projection(rec['data'])
    ok=rec['data']['additional']['passed']
    use=('The centered projection passed the added controls. Report only supported directions.'
         if ok else 'The centered projection exceeded the overshoot limit. No human fit was opened.')
    spec=dict(week=16,question='How many dimensions help predict a paired recording or a second set of measurements?',
        short='Can a paired view predict more than rank two?',
        prediction='The registered speech prediction favored higher rank. This description checks shared prediction only.',
        source='[RAVDESS](https://zenodo.org/records/1188976) and [validation](https://doi.org/10.1371/journal.pone.0196391.s004), '
               '[Hilton and Moser](https://zenodo.org/records/5525161), and [Seamless Interaction](https://github.com/facebookresearch/seamless_interaction). '
               'Inventory only for [Emo-FilM](https://openneuro.org/datasets/ds004872/versions/1.0.3), '
               '[GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions), '
               '[ISEAR](https://www.ims.uni-stuttgart.de/data/deisear) and [CoAuthor](https://coauthor.stanford.edu/). '
               'See the [design](../../design/stage-15/week16/SPEECH_2_RANK.md) for terms and exclusions.',
        sample='Speakers count once per comparison. Observations count recordings, conversation sides, films or rating records. '
               'In the inventory a CoAuthor file is a session log. No writer count is inferred.',
        method='Select canonical dimensions in inner folds and score held groups. Gains are Gaussian log-score differences '
               'in nats per response coordinate. Intervals use 2,000 paired resamples of actors, speakers or connected groups. '
               'Rank entries list distinct values in ascending order. The common ranks were available in every fold. '
               'The extra controls count overshoots by more than two and recovery within two dimensions across 200 panels. '
               'The [original method screen](W16-SPEECH-2-cal.md) and all exclusions still apply.',
        verdict='description',basis=use+' Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure covers acoustic and rating measurements. '
               'Film raters connect the entire panel. Nested regression, energy, temporal and rater models failed controls. '
               'Art and ToMpathy should not assign a psychological label to a fitted dimension.',
        limit=rec['data']['limit'],status='Aggregate release',
        withheld='No media, words, embeddings, file keys, per-fold results or individual estimates are released.')
    spec['class']='P'
    week16_pairs.save_projection('SPEECH-2',rec,spec,rows,'description',
       dict(holm=verified(w.HOLM)['terminal_sha256'],bank=verified('SPEECH-2-cal')['terminal_sha256'],
            protocol=filehash(w.DESIGN/'SPEECH_2_RANK.md')))


def anxiety_grid():
    """Public labels and denominators are fixed independently of the worker."""
    common=['insecurity and shame','sadness group','anger and resentment','low relaxation']
    gains=['gain vs threat','gain vs stress','gain vs threat and sadness']
    for code,n,s,t in [('0057',1678,37264,24693),('0056',307,17989,11471)]:
        expanded=common[:3]+['task scanning']
        if code=='0057':
            expanded+=['research code two minus one']
        expanded+=['overwhelm and low relaxation']
        for tag,obs,keys in [('social',s,common+gains),('task',t,common+gains),
               ('task expanded',t,expanded+gains),('task minus social',s+t,common)]:
            for k in keys:
                yield code+' '+tag,k,n,obs
    for y,x in [('worrying','nervous'),('nervous','worrying')]:
        for k in (x,'depressed','stressed','gain vs '+x,'gain vs stressed','gain vs '+x+' and depressed'):
            yield '0040 '+y,k,218,35348


def anxiety_projection(raw):
    import math
    require(raw['qualified'] is False and raw['retain'] is False and raw['sample']==2000,
            'Failed calibration cannot be reversed')
    grid=list(anxiety_grid())
    rows=raw['rows']
    require(len(grid)==65 and len(rows) in (65,73),'Incomplete coverage')
    if len(rows)>65:
        count=rows[65]['people']
        require(type(count)==int and 11<=count<=82,'Unverified rater pool')
        grid.extend(('GoEmotions',method+' '+key,count,1532)
            for key in ('fear','sadness or grief','anger or annoyance','curiosity or confusion')
            for method in ('Dirichlet','raw'))
    estimates=[]
    controls=[]
    for r,(tag,key,n,obs) in zip(rows,grid,strict=True):
        require((r['panel'],r['term'],r['people'],r['obs'])==(tag,key,n,obs) and n>=11,'Wrong cohort')
        rivals={} if tag=='GoEmotions' else {'gaussian':'smooth cloud','noise':'correlated error'}
        require(set(r)=={'people','term','panel','obs','estimate',*rivals},'Unexpected field')
        for name,suffix in [('estimate',''),*rivals.items()]:
            est,lo,hi=r[name]
            require(all(type(v) in (int,float) and math.isfinite(v) for v in (est,lo,hi)) and lo<=hi,
                    'Invalid paired interval')
            if tag=='GoEmotions':
                require(all(abs(v)<=1 for v in (est,lo,hi)),'Out of range rating contrast')
            title=tag+' · '+key
            if suffix:
                controls.append(field(title+' · '+suffix,est,n,lo,hi,kind='control',obs=obs))
            else:
                estimates.append(field(title,est,n,lo,hi,obs=obs))
    return estimates+controls


def register_anxiety(rec):
    rows=anxiety_projection(rec['data'])
    bank=verified('SPEECH-3-cal')
    require(bank['data']['qualified'] is False,'Wrong screen')
    source='[EMOTIONS](https://doi.org/10.5334/jopd.83) 0057 and 0056 under CC BY 4.0. '
    source+='[College Experience](https://doi.org/10.1145/3643501) 0040 under CC BY-NC-SA 4.0. '
    source+='[GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions) under Apache 2.0.'
    votes=('The comment comparison pairs marked and unmarked ratings within 1,532 comments. Size counts raters. '
           'Each binary label contrast uses a Dirichlet prior of one half per category and a raw check.'
           if len(rec['data']['rows'])==73 else 'The paired rater groups lacked release support.')
    spec=dict(week=16,question='How do reports of anxiety vary with other answers in social and task settings?',
        short='Which answers accompany anxiety across settings?',
        prediction='A five-component description should add at least .005 nats per held person over simpler models '
                   'and the weights should change between settings. The calibration failed.',
        source=source,
        sample='Require both settings within a diary. The route intersection in 0057 is 1,678 people. '
               'The planning count of 1,578 was used only for calibration. Diary 0056 contributes 307 people. '
               'Diary 0040 has 218 people with complete joint answers. '+votes,
        method='The [fallback design](../../design/stage-15/week16/SPEECH_3_DESCRIPTION.md) gives each mapping. '
               'Slopes are latent response steps per full predictor range in a left-censored model with a person intercept. '
               'Gains are nats per person across five held folds. Intervals use 2,000 whole-person or whole-comment draws '
               'with one-step slope updates. Control rows summarize 200 fixed-fit diagnostics each, with smooth covariance '
               'or reporting errors correlated at −.10. The common measures alone enter the task minus social difference.',
        verdict='description',basis='The [calibration](W16-SPEECH-3-cal.md) failed. The social route has no scanning '
               'or overwhelm questions. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Prior exposure includes 0057. '
               'Art and ToMpathy cannot identify distinct drives from the fitted weights.',
        limit=rec['data']['limit'],status='Aggregate release',
        withheld='No individual ratings, text, cluster keys, predictions or respondent weights are released.')
    spec['class']='P'
    week16_pairs.save_projection('SPEECH-3',rec,spec,rows,'description',
        dict(holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],
             protocol=filehash(w.DESIGN/'SPEECH_3_DESCRIPTION.md')))


def wash2b_projection(raw):
    """Construct release labels only from a fixed inventory."""
    import math
    from runners.drive.cards import week16_wash_2b as card
    require(raw['sample']==2000 and raw['qualified'] is False and raw['retain'] is False,
            'Session failure remains binding')
    grid=[(src,target,assay) for src,layout in card.LAYOUT.items()
          for target in ('pooled',*layout[-1]) for assay in card.ASSAYS]
    require(len(raw['rows'])==len(grid)==36,'Incorrect assay coverage')
    estimates=[]
    controls=[]
    def check(data,minimum):
        n,v=data['people'],data['dates']
        require(type(n)==type(v)==int and 11<=n<=max_people and minimum*n<=v<=max_dates,
                'Check participant or visit support')
        return n,v
    def interval(entry):
        x,l,h=entry
        require(all(type(v) in (int,float) and math.isfinite(v) and abs(v)<=1+1e-9
                    for v in (x,l,h)) and l<=h,'Invalid standardized interval')
        return x,l,h
    keys={'source','target','assay'}
    names={'correlation':'mean personal r','slope':'random slope'}
    rivals={'gaussian':'matched Gaussian','noise':'correlated error'}
    for row,(src,target,assay) in zip(raw['rows'],grid,strict=True):
        require((row['source'],row['target'],row['assay'])==(src,target,assay),'Wrong assay order')
        if row.get('held') is True:
            require(set(row)==keys|{'held'},'Unexpected value in a withheld cell')
            continue
        max_people,max_dates=card.LAYOUT[src][:2]
        n,v=check(row,2)
        fields=keys|{'people','dates','controls',*names}
        require(set(row) in (fields,fields|{'three'}) and set(row['controls'])==set(rivals),
                'Unexpected assay fields')
        prefix=' · '.join((src,target,assay))+' · '
        for metric,label in names.items():
            x,l,h=interval(row[metric])
            estimates.append(field(prefix+label,x,n,l,h,obs=v))
            if assay=='progesterone' and metric=='correlation':
                estimates.append(field(prefix+'larger absolute endpoint of r',max(abs(l),abs(h)),n,obs=v))
        if 'three' in row:
            data=row['three']
            require(set(data)=={'people','dates','correlation'},'Unexpected sensitivity fields')
            n3,v3=check(data,3)
            require((n3==n or n-n3>=11) and v-v3==2*(n-n3),'Check complementary support')
            x,l,h=interval(data['correlation'])
            estimates.append(field(prefix+'mean personal r with at least three dates',x,n3,l,h,obs=v3))
        for control,desc in rivals.items():
            data=row['controls'][control]
            require(set(data)==set(names),'Incomplete diagnostic')
            for metric,label in names.items():
                x,l,h=interval(data[metric])
                controls.append(field(prefix+desc+' · '+label,x,n,l,h,kind='control',obs=v))
    return estimates+controls


def register_wash_2b(rec):
    rows=wash2b_projection(rec['data'])
    bank=verified('WASH-2-cal')
    failed={r['arm'] for r in bank['data']['rows'] if r['arm'] in ('face sessions','disgust sessions')
            and r['panels']==200 and r['limit']==10 and r['calls']>10}
    require(len(failed)==2 and bank['data']['qualified'] is False,'Check session calibration')
    spec=dict(week=16,question='Do changes in hormone levels accompany changes in the same person’s ratings?',
        short='Do hormone levels and ratings vary together across visits?',
        prediction='The row predicts a mean within-person progesterone correlation inside ±.06 for face and disgust '
                   'ratings. The sheet’s summary gives a narrower ±.05. Report the interval and its larger absolute '
                   'endpoint without treating either threshold as evidence of equivalence.',
        source='Jones and colleagues, [face preferences](https://osf.io/9b4y7/) under CC BY 4.0 and '
               '[disgust ratings](https://osf.io/93n2d/) for local tests only. No licence stated for the latter.',
        sample='The face inventory has 598 people across 3,842 dates and the disgust inventory has 375 across 2,276. '
               'They may overlap. Analyze each separately. Use only visits explicitly coded zero for pill use. '
               'Each comparison requires at least two paired dates and variation in both measures. '
               'Size counts people. Observations count person-dates.',
        method='The [analysis plan](../../design/stage-15/week16/WASH_2B.md) averages available ratings by date '
               'within each task and separately by its original codes. Standardize both measures within person. '
               'Compare the equal-person mean correlation with a random slope fitted by restricted maximum likelihood. '
               'Intervals use 2,000 whole-person draws. A sensitivity check excludes two-date contributors. '
               'Control intervals show the middle 95% of 200 synthetic panels per diagnostic, matching covariance '
               'or adding errors correlated at −.10. The sign follows the original rating codes.',
        verdict='description',basis='Both [session shuffles](W16-WASH-2-cal.md) exceeded the allowance. '
               'Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Art and ToMpathy cannot infer an endocrine mechanism '
               'or a person’s motives from these ratings.',
        limit=rec['data']['limit'],status='Aggregate release',
        withheld='No person, visit key, individual assay, rating or prediction is released.')
    spec['class']='P'
    week16_pairs.save_projection('WASH-2b',rec,spec,rows,'description',
        dict(holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],
             protocol=filehash(w.DESIGN/'WASH_2B.md')))


def wash2c_projection(raw):
    import math
    from runners.drive.cards import week16_wash_2c as card
    require(set(raw)=={'sample','rows','retain','qualified','limit'} and raw['sample']==2000
            and raw['qualified'] is False and raw['retain'] is False,'Unapproved comparison')
    grid=[('diary',y,x) for y in card.RATINGS for x in card.EXPOSURES]+[('mmash',y,None) for y in card.MM]
    require(len(raw['rows'])==len(grid)==15,'Incomplete companion grid')
    rows=[]
    controls=[]
    mm_count=set()
    held=[]
    def add(label,interval,n,obs,control='',bounded=False):
        value,lo,hi=interval
        require(all(type(v) in (int,float) and math.isfinite(v)
                    and (not bounded or abs(v)<=1+1e-8) for v in interval)
                and lo<=hi,'Invalid release interval')
        target=controls if control else rows
        target.append(field(label+control,value,n,lo,hi,kind='control' if control else 'descriptive',obs=obs))
    rivals={'gaussian':' · Gaussian','noise':' · correlated noise'}
    labels={'correlation':' · mean personal r','slope':' · random slope'}
    for row,(src,outcome,x) in zip(raw['rows'],grid,strict=True):
        require((row['source'],row['target'],row.get('exposure'))==(src,outcome,x),'Source or outcome mismatch')
        keys={'source','target'} if src=='mmash' else {'source','target','exposure'}
        if row.get('held') is True:
            require(set(row)==keys|{'held'},'Unscreened field in held comparison')
            held.append('MMASH '+outcome if src=='mmash' else '0017 '+x+' with '+outcome)
            continue
        n=row['people']
        require(type(n)==int and n>=11,'Unsupported release')
        if src=='mmash':
            require(n<=21 and set(row)==keys|{'people','estimate',*rivals},'Unexpected paired fields')
            mm_count.add(n)
            bounded=outcome in card.MM[1:4]
            title='MMASH · '+outcome
            if bounded:
                title+=' · correlation with log ratio change'
            add(title,row['estimate'],n,2*n,bounded=bounded)
            for tag,suffix in rivals.items():
                add(title,row[tag],n,2*n,suffix,bounded)
            continue
        count=row['dates']
        base=keys|{'people','dates','controls',*labels}
        require(n<=43 and type(count)==int and 2*n<=count<=3969 and set(row) in (base,base|{'three'})
                and set(row['controls'])==set(rivals),'Unexpected diary fields')
        title='0017 · '+outcome+' · '+x
        for metric,suffix in labels.items():
            add(title+suffix,row[metric],n,count,bounded=True)
            for tag,marker in rivals.items():
                stats=row['controls'][tag]
                require(set(stats)==set(labels),'Incomplete diary rival')
                add(title+suffix,stats[metric],n,count,marker,True)
        if 'three' in row:
            r=row['three']
            require(set(r)=={'people','dates','correlation'} and type(r['people'])==type(r['dates'])==int
                    and 11<=r['people']<=n and (r['people']==n or n-r['people']>=11)
                    and 3*r['people']<=r['dates']==count-2*(n-r['people']),'Three-date support')
            add(title+' · mean personal r with three or more dates',r['correlation'],r['people'],r['dates'],
                bounded=True)
    require(len(mm_count)<=1 and sum(s.startswith('MMASH ') for s in held) in (0,5),
            'MMASH support must be common')
    require('0017 coffee with state_anxiety' in held,'Paired coffee question requires a new support review')
    return rows+controls,held


def register_wash_2c(rec):
    rows,held=wash2c_projection(rec['data'])
    bank=verified('WASH-2-cal')
    arm,=[r for r in bank['data']['rows'] if r['arm']=='stationary AR']
    require(arm['calls']<=arm['limit']==10 and arm['panels']==200 and bank['data']['qualified'] is False,
            'Review changed calibration')
    spec=dict(week=16,question='Do energy and anxiety change together on coffee days, and do overnight changes '
              'in the hormone ratio track changes in beat intervals?',
        short='How do daily ratings and overnight physiological measures vary?',
        prediction='The row predicted higher positive_energy and state_anxiety with coffee. The private case '
                   'prediction concerned slowing during a taper. The paired diary question lacks support.',
        source='[Jang (2024)](https://doi.org/10.1038/s41597-024-04147-6), openESM 0017 under CC BY 4.0. '
               'Rossi et al., [MMASH 1.0.0](https://doi.org/10.13026/cerq-fc86), PhysioNet under ODbL 1.0. '
               'The [single-case study](https://osf.io/j4fg8/) under CC BY 4.0 remains local.',
        sample='The diary contains 43 people with dated responses. Use in-range state_anxiety scores only, without '
               'carrying answers forward. The MMASH comparisons require both assay samples, sleep, state anxiety and '
               'two eligible beat windows for the same person. Size counts distinct people. Observations count '
               'paired days in the diary and two sample occasions per person in MMASH.',
        method='The [analysis plan](../../design/stage-15/week16/WASH_2C.md) specifies person-centered standardized '
               'slopes, personal correlations and an adjusted coffee check. Coffee compares code 1 with 0. '
               'hr_acrophase drift uses consecutive days and assumes hours. MMASH uses wake minus bedtime log '
               'cortisol over melatonin and last minus first sleep hour log RMSSD, a measure of beat variation. '
               'The change regression allows random slopes and a common waking shift. Intervals use 2,000 '
               'whole-person draws. Controls show central ranges over 200 Gaussian or correlated-error panels.',
        verdict='description',basis='The [shared calibration](W16-WASH-2-cal.md) failed the two session checks. '
               'The stationary lag screen passed. The diary cannot resolve the paired prediction. '
               'Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Art and ToMpathy cannot infer a causal Stress effect.',
        limit='The coffee wording and rating anchors are unclear. The timing convention and standardized '
              'associations cannot establish changes caused by caffeine or a hormonal mechanism.',
        status='Aggregate release',
        withheld='Insufficient within-person support for '+', '.join(held)+'. The case was checked on the '
                 'workstation with 20-prompt mean blocks. No individual measurement, case estimate or phase summary '
                 'is released. The provider’s study design is the only public case information.')
    spec['class']='P'
    week16_pairs.save_projection('WASH-2c',rec,spec,rows,'description',
        dict(holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],
             protocol=filehash(w.DESIGN/'WASH_2C.md')))


def spatial_projection(raw):
    import math
    from runners.drive.cards import week16_wash_3 as card
    require(set(raw)=={'rows','sample','support','retain','limit','atlas'} and raw['sample']==400
            and raw['retain'] is False and len(raw['rows'])==13,'Unexpected atlas release')
    tracers={k+'_'+t for k,group in card.TRACERS.items() for t in group}
    require(set(raw['atlas'])==tracers and all(v==[132032,132032] for v in raw['atlas'].values()),
            'Incomplete tracer support')
    expected={s+' '+name for s,name,pair in card.grid() if not pair}
    require(set(raw['support'])==expected,'Unexpected source field')
    estimates,contrast,controls,held=[],[],[],[]
    for (src,name,pair),r in zip(card.grid(),raw['rows'],strict=True):
        title=src+' '+name
        require(set(r)=={'key','calls','estimates'} and r['key']==title
                and type(r['calls'])==int and 0<=r['calls']<=200,'Unexpected shape control')
        controls.append(field(title+' · false calls',r['calls'],200,kind='control',unit='panels'))
        if not pair:
            a,b=raw['support'][title]
            require(type(a)==type(b)==int and min(a,b)>=11,'Sparse term')
            if src=='CANlab':
                require(a==b==132032,'Missing volume coverage')
            else:
                require(a+b==10204,'Study count mismatch')
                controls.append(field(title+' · with term',a,a+b,kind='support',unit='MNI studies'))
        if r['calls']>12:
            require(r['estimates']==[],'Failed field cannot contribute a score')
            held.append(title)
            continue
        for target,result in zip(card.targets(pair),r['estimates'],strict=True):
            label=target+' · '+title
            value,lo,hi,p=result
            require(all(type(v)==float and math.isfinite(v) and abs(v)<=1 for v in result)
                    and lo<=hi and 1/1001<=p<=1 and abs(1001*p-round(1001*p))<1.e-8,
                    'Invalid reference distribution')
            (contrast if pair else estimates).append(field(label+' · r [spatial null]',value,400,
                lo,hi,unit='parcels',obs=1000))
            controls.append(field(label+' · two-sided tail',p,1000,unit='surrogates',kind='control'))
    return contrast+estimates+controls,held,len(contrast)+len(estimates)


def register_spatial(rec):
    from runners.drive.cards import week16_wash_3 as card
    check=REPO/'tools/week16_spatial_check.py'
    rows,held,n=spatial_projection(rec['data'])
    pins=read(w.STATE/'reviews'/read(w.completed('WASH-3')/'RESERVATION.json')['review']['review'])['pins']
    require(filehash(card.PLAN)==pins[str(card.PLAN.resolve())]
            and filehash(Path(card.__file__))==pins[str(Path(card.__file__).resolve())],'Spatial plan drift')
    proof=next((v for p in sorted((w.STATE/'inspections').glob('spatial-*.json'))
                if (v:=read(p))['terminal']==rec['terminal_sha256'] and v['source']==filehash(check)
                and v['verified'] is True and v['estimates']==n and v['profiles']==13),None)
    bank=verified('WASH-3-cal')
    require(proof and bank['data']['qualified'],'Independent spatial check required')
    spec=dict(week=16,question='Do cortical receptor maps align with predicted functional maps?',
        short='Do receptor distributions follow functional maps across the cortex?',
        prediction='Positive differences for D1 and FDOPA versus MU on reward versus social interaction, '
                   '5HT1a and CB1 versus 5HT2a on fear versus default mode, and VAChT and M1 versus NAT on sensory versus salience.',
        source='[Hansen et al.](https://doi.org/10.1038/s41593-022-01186-3), CC BY-NC-SA 4.0. '
               '[Original studies and cohort sizes](../../design/stage-15/week16/WASH_3.md#pet-source-key). '
               '[CANlab](https://github.com/canlab/Neuroimaging_Pattern_Masks), GPL-3.0 repository. '
               '[Neurosynth v7](https://github.com/neurosynth/neurosynth-data), deprecated release under ODbL 1.0.',
        sample='Fifteen group templates for ten targets and 400 cortical parcels. The two functional sources may '
               'overlap. Counts for the v7 terms refer to studies. Individual participant records were unavailable.',
        method='[Public volume comparison](../../design/stage-15/week16/WASH_3.md). Each Pearson correlation '
               'is followed by the central 95% band under 1,000 unrelated spatially matched fields. This is a '
               'null reference, not uncertainty across people. Each field passed through 200 simulated tests. '
               'More than twelve false calls withholds that field. The paired contrasts correlate differences of '
               'standardized profiles. The table includes two-sided tails without multiplicity adjustment.',
        verdict='description',
        basis='The [original screen](W16-WASH-3-cal.md) passed. The finer controls held '
              +str(len(held))+' fields. A [second implementation](../../../tools/week16_spatial_check.py) '
              'verified all '+str(n)+' correlations, bands and tails. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. '
              'Exposure is limited to aggregate maps. Art and ToMpathy cannot assign a transmitter to a feeling from these data.',
        limit='Different cohorts provide these group maps, so overlap cannot establish transmitter release, '
              'a subcortical effect or a causal mechanism.',
        status='Public volumetric fallback',
        withheld='Failed shape screens require a separately qualified calibration. Affected fields include '
                 +', '.join(held)+'. HCP needs verified contrast and spatial keys, an eligible reader and a matched bank. '
                 'Horikawa cannot clear the participant floor. Neither source contributes an estimate.')
    spec['class']='P'
    week16_pairs.save_projection('WASH-3',rec,spec,rows,'description',dict(protocol=filehash(card.PLAN),
        holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],
        independent=proof['source'],verified_correlations=n))


def meeting_projection(raw):
    import math
    from runners.drive.cards import week16_room_meetings as card
    require(set(raw)=={'rows','sample','retain','limit'} and raw['sample']==218
            and raw['retain'] is False,'Meeting scope')
    rows=[]
    rest=[]
    expected=[(138,140,35),(74,52,1),(6,24,6)]
    for source,r,match in zip(card.SOURCES,raw['rows'],expected,strict=True):
        keys={'rooms','people','components','source','windows','missed','measures'}
        extra={'AMI':{'components_ci'},'GAP':{'task'},'ICSI':set()}
        n=r['rooms']
        require(r['source']==source and set(r)==keys|extra[source]
                and (n,r['people'],r['components'])==match and r['people']>=11
                and r['missed']==0 and len(r['windows'])==2 and
                all(type(v)==int and v>=n for v in r['windows']),'Unverified room support')
        def append(title,triple,destination,bounded=True):
            require(len(triple)==3 and all(type(v)==float and math.isfinite(v) and
                    (not bounded or abs(v)<=1+1e-10) for v in triple)
                    and triple[1]<=triple[2],'Bad room interval')
            destination.append(field(source+' · '+title,triple[0],n,*triple[1:],unit='rooms',obs=r['people']))
        for key in ('measures','components_ci'):
            if key not in r:
                continue
            for label,t in zip(card.METRICS,r[key],strict=True):
                if key=='components_ci':
                    append(label+' · shared-speaker resampling',t,rest)
                else:
                    append(label,t,rows if label=='paired entry difference' else rest)
        for label,count in zip(['distinct people','linked components','focal windows','comparison windows'],
                               [r['people'],r['components'],*r['windows']],strict=True):
            rest.append(field(source+' · '+label,count,n,kind='support',unit='rooms'))
        if source=='GAP':
            task=r['task']
            require(set(task)=={'means','slopes','exact'},'Missing GAP endpoint')
            for name,avg,beta,p in zip(card.OUTCOMES,task['means'],task['slopes'],task['exact'],strict=True):
                append(name+' · mean',avg,rest,False)
                append(name+' · slope per 0.1 higher midpoint diversity',beta,rest,False)
                require(type(p)==float and 0<p<=1 and abs(p*720-round(p*720))<1.e-9,'Permutation count')
                rest.append(field('GAP · '+name+' · exact two-sided tail',p,720,unit='permutations',kind='control'))
    return rows+rest


def register_meetings(rec):
    from runners.drive.cards import week16_room_meetings as card
    proof=next((v for p in sorted((w.STATE/'overhead').glob('room-verification-*.json'))
                if (v:=read(p))['terminal']==rec['terminal_sha256'] and v['verified']==list(card.SOURCES)),None)
    bank=verified('ROOM-1-cal')
    pins=read(w.STATE/'reviews'/read(w.completed('ROOM-meetings')/'RESERVATION.json')['review']['review'])['pins']
    require(proof and bank['data']['qualified'] and filehash(card.PLAN)==pins[str(card.PLAN.resolve())]
            and filehash(Path(card.__file__))==pins[str(Path(card.__file__).resolve())],'Meeting verification')
    rows=meeting_projection(rec['data'])
    spec=dict(week=16,question='Does someone outside the last speaking pair enter after a question or proposal?',
        short='Who speaks next after a question or proposal in a meeting?',
        prediction='Entry should increase after questions or proposals. More balanced early participation '
                   'may accompany higher Group_Sat and lower AGS in the survival exercise.',
        source='[AMI](https://groups.inf.ed.ac.uk/ami/download/) and '
               '[ICSI](https://www.sri.com/wp-content/uploads/2021/12/the_icsi_meeting_recorder_dialog_act_mrda_corpus.pdf) '
               'manual annotations under CC BY 4.0. [GAP](https://www.convokit.cornell.edu/documentation/gap.html) '
               'under CC BY-NC 4.0.',
        sample='Include at least four active participants and both kinds of event. AMI uses scenario meetings, '
               'ICSI the core edition once, and GAP all eligible task groups. Observations count distinct '
               'people, who may appear in multiple rooms. Support rows count eligible windows and speaker links.',
        method='[Meeting design](../../design/stage-15/week16/ROOM_MEETINGS.md). Compare entry after '
               'elicitation versus information or suggestion in AMI, question versus statement in ICSI, and '
               'proposal versus no decision label in GAP. Tied starts cannot determine who spoke next. '
               'Diversity is normalized Simpson diversity. Changes run from halfway to three quarters. '
               'Intervals use 2,000 whole-room draws or whole linked sets for AMI. GAP slopes use 2,000 '
               'paired room residual draws. Lower AGS means closer agreement with the expert ranking.',
        verdict='description',basis='An independent reconstruction matched the entry fractions, diversity, '
               'GAP slopes and all-permutation tails. The [original screen](W16-ROOM-1-cal.md) covers a different '
               'prediction task. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers observable turns. '
               'Art and ToMpathy cannot infer private agreement from a silent turn.',
        limit='The next act need not answer the prior speaker, repeated speakers connect all eligible ICSI meetings '
              'and only six four-person GAP meetings support the outcome slopes.',
        status='Aggregate release',withheld='A single connected component precludes an independent ICSI component '
               'interval. GAP has no repeated speakers across eligible rooms. Private starting choices would '
               'require a verified pre-discussion record. No quotations or individual outcomes are released.')
    spec['class']='P'
    week16_pairs.save_projection('ROOM-meetings',rec,spec,rows,'description',dict(protocol=filehash(card.PLAN),
        holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],independent=proof['verified']))


def repair_projection(raw):
    import math
    from runners.drive.cards import week16_repair_1 as card
    require(set(raw)=={'rows','sample','retain','limit'} and raw['sample']==2000
            and raw['retain'] is False,'Dialogue scope')
    expected=[(1714,1714,2369,'pairs'),(2962,6800,3589,'posts'),(1012,1012,756,'dialogues')]
    main=[]
    rest=[]
    for src,r,(groups,obs,people,unit) in zip(card.CORPORA,raw['rows'],expected,strict=True):
        require(set(r)=={'source','people','groups','observations','active','rows'}
                and src==r['source'] and (r['groups'],r['observations'],r['people'])==(groups,obs,people)
                and people>=11 and r['active']==list(card.MARKERS),'Dialogue release support')
        labels=['offer vs nuisance','warmth vs nuisance','norm vs nuisance','all vs nuisance']
        if src=='Persuasion':
            labels.append('norm by recipient scales vs all')
        labels+=['offer vs warmth','offer minus warmth log odds','offer vs norm','offer minus norm log odds']
        for label,(actual,val,lo,hi) in zip(labels,r['rows'],strict=True):
            require(label==actual and all(type(t)==float and math.isfinite(t) for t in (val,lo,hi))
                    and lo<=hi,'Invalid reply contrast')
            suffix='' if label.endswith('log odds') else ' · nats'
            dest=main if label=='offer vs warmth' else rest
            dest.append(field(src+' · '+label+suffix,val,groups,lo,hi,obs=obs,unit=unit))
        rest.append(field(src+' · distinct contributors',people,groups,kind='support',obs=obs,unit=unit))
    return main+rest


def register_repair(rec):
    from runners.drive.cards import week16_repair_1 as card
    proof=next((v for p in sorted((w.STATE/'overhead').glob('repair-verification-*.json'))
                if (v:=read(p))['terminal']==rec['terminal_sha256'] and v['verified']==list(card.CORPORA)
                and v['estimates']==25),None)
    bank=verified('REPAIR-1-cal')
    pins=read(w.STATE/'reviews'/read(w.completed('REPAIR-1')/'RESERVATION.json')['review']['review'])['pins']
    require(proof and filehash(card.PLAN)==pins[str(card.PLAN.resolve())]
            and filehash(Path(card.__file__))==pins[str(Path(card.__file__).resolve())],'Reply verification')
    gates={r['arm']:r for r in bank['data']['rows']}
    require(set(gates)==set(card.ARMS) and all(g['panels']==200 and 0<=g['calls']<=g['limit']==10
            for g in gates.values()),'Dialogue control')
    rows=repair_projection(rec['data'])
    spec=dict(week=16,question='Does a concrete offer predict which discussion stays civil, which challenge '
              'earns an award or which recipient donates?',
        short='Do concrete offers predict outcomes better than warmth alone?',
        prediction='Concrete changes without moralizing should outperform bare warmth in matched discussions '
                   'and normative appeals in persuasion, especially among resistant recipients.',
        source='[Conversations Gone Awry](https://convokit.cornell.edu/documentation/awry.html) and '
               '[Winning Arguments](https://www.convokit.cornell.edu/documentation/winning.html) '
               'for local research under the archived terms. No text redistribution assumed. '
               '[Persuasion for Good](https://gitlab.com/ucdavisnlp/persuasionforgood) author release under Apache 2.0.',
        sample='Use the second nonheading comment in each opening exchange before an attack, one unedited labelled '
               'direct challenge per message by someone other than the original poster, or the first three persuader '
               'turns. Distinct contributors count second commenters, challengers and recipients respectively. '
               'B6 greater than zero records a donation. B7 counts turns.',
        method='The [reply design](../../design/stage-15/week16/REPAIR_1.md) holds each pair, original post or '
               'dialogue together in five folds. Conditional and ordinary ridge logits use fixed positions and cubic '
               'terms for log length and politeness. Offer marks a proposed concrete change without normative terms. '
               'Warmth excludes concrete offers. Norm marks moral language. All includes all three indicators. '
               'The donation models include five recipient foundation scores and rational.x. The interaction adds '
               'their products with norm. Positive gains in nats per pair, challenge or dialogue favor the first model. '
               'Positive adjusted log odds favor the offer for the named outcome at average scale values. '
               'Intervals use 2,000 whole-cluster draws of held-out scores or approximate one-step changes in '
               'full-sample coefficients.',
        verdict='description',basis='All three arms passed the [permutation screen](W16-REPAIR-1-cal.md). '
              'A second solver reproduced all 25 point estimates with the same features and folds. '
              'Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers public replies. '
              'Art and ToMpathy cannot infer a speaker’s intention from a lexical marker.',
        limit='The hand-built vocabulary and politeness screen are proxies. Authors can recur across clusters, '
              'unmarked revisions can remain, and these selected discussions cannot establish causation.',
        status='Aggregate release',withheld='The sources lack comparable pretreatment measures of anger and '
               'resistance. That subgroup comparison remains unavailable. No quotations, identities or individual '
               'outcomes are released.')
    spec['class']='P'
    week16_pairs.save_projection('REPAIR-1',rec,spec,rows,'description',dict(protocol=filehash(card.PLAN),
        holm=verified(w.HOLM)['terminal_sha256'],bank=bank['terminal_sha256'],independent=proof['verified']))


def candor_input_hold():
    """Reflect the last verified source check. New evidence always requires review."""
    path=w.STATE/'inspections'/'candor-input-status.json'
    if not path.exists():
        return None
    item=read(path)
    if (item.get('source_check')==filehash(REPO/'runners/drive/cards/week16_candor_support.py')
            and item['verified_trio'] and item['attention_key_pending'] and item['oversize_all']):
        return item['at']


def acoustic_clearance():
    path=w.STATE/'inspections'/'candor-projection-b3431cd302af.json'
    if not path.exists() or not candor_input_hold():
        return None
    p=read(path)
    old=read(path.with_name('candor-input-status.json'))
    if (p['unit']=='W16-SPEECH-candor' and p['delivery'].startswith('b3431cd302af')
            and p['verified_projection_hash'] and p['schema'] and p['companion_pins_checked']
            and p['reader_pin']==filehash(REPO/'runners/drive/cards/week6_sealed_support_v1.py')
            and p['charged_with_three_pass_reservation']<=p['maximum']==2000000000
            and p['provider_attention']==old['attention_hash'] and p['attention_key_pending']
            and p['scientific_admission'] is False):
        return p['at']


def published_reports(reports):
    # A later return changes the shared digest and ledgers. Keep proof for each
    # unchanged release bound to its own Markdown, CSV and aggregate record.
    proofs=sorted((w.STATE/'published').glob('*.json'),key=lambda x:x.stat().st_mtime)
    known=set()
    last={}
    for path in proofs:
        proof=read(path)
        if path.stem!=proof.get('commit') or not proof.get('verified_at'):
            continue
        last=proof
        for u in set(reports).intersection(proof['units']):
            targets=[rr.OUT/('W16-'+u+ext) for ext in ('.md','.csv')]+[w.PUB/(u+'.json')]
            if all(p.is_file() and proof['files'].get(p.relative_to(REPO).as_posix())==filehash(p)
                   for p in targets):
                known.add(u)
    return sorted(known),last


def coverage_status(u,status,successful,reports,published=()):
    """Keep the checker's own action visible while the lead awaits paired filing."""
    if u in published:
        return 'landed, verified on GitHub','closed'
    if u in reports:
        return 'filed locally, publication pending','waiting'
    if u in successful:
        if u in w.LEADS and 'CHECK16-'+u not in successful:
            return 'verified locally, awaiting CHECK16-'+u,'waiting'
        return status,'file'
    if status in ('running','admitted') or status.startswith('running · '):
        return status,'running'
    if status=='recover':
        return status,'recover'
    return status,'build' if status=='build and qualify' else 'waiting'


def reserve_drained(active, reports, hold):
    """Date the empty runnable list from the final block, never from a later rebuild."""
    unit=w.RESERVE[-1]
    if not hold or unit not in reports or set(active)-set(reports)!={'SPEECH-candor'}:
        return None
    home=w.completed(unit)
    reservation=read(home/'RESERVATION.json')
    number=reservation['block']
    folder=w.STATE/'blocks'/number
    done=read(folder/'BLOCK_DONE.json')
    require(reservation['unit']=='W16-'+unit and done['block']==number and done['plan']==filehash(folder/'PLAN.json') and
            read(folder/'PLAN.json')['items']==[reservation['review']] and
            done['states']=={'W16-'+unit:'complete'},'Unverified last reserve block')
    stamp=datetime.fromisoformat(done['at'])
    require(stamp.tzinfo and stamp>=datetime.fromisoformat(read(home/'COMPLETE.json')['at']),
            'Invalid reserve completion time')
    return stamp.astimezone(timezone.utc)


def build(file=False):
    w.PUB.mkdir(parents=True,exist_ok=True)
    roster=w.BASE[:-4]+w.CONDITIONAL+w.RESERVE
    ready=read(w.STATE/'R46.json')['after_wave3']
    active=[k for k in roster if k in w.BASE or k in ready]
    done={p.parent.name:read(p)['unit'][4:] for p in w.RAW.glob('*/COMPLETE.json')}
    successful=set(done.values())
    if KEY not in successful:
        successful.discard('REPAIR-bind')
    jobs={}
    costs={}
    for d in sorted(w.RAW.glob('W16-*')):
        res=read(d/'RESERVATION.json')
        unit=res['unit'][4:]
        if (d/'COST.json').exists():
            costs[d.name]=read(d/'COST.json')['cpu_seconds']
        if (d/'FAILED.json').is_file():
            jobs[unit]='recover'
        elif (d/'COMPLETE.json').is_file():
            jobs[unit]='verified locally'
        elif (d/'START.json').exists():
            from runners.stage9.process_identity import is_same_live_process
            jobs[unit]='running' if is_same_live_process(read(d/'START.json')['native']) else 'recover'
        else:
            jobs[unit]='admitted'
    from tools.week16_block import DEEP,PARTS
    if DEEP not in jobs and any(k in jobs for k in PARTS):
        finished=sum(k in successful for k in PARTS)
        running=sum(jobs.get(k)=='running' for k in PARTS)
        jobs[DEEP]=('recover' if any(jobs.get(k)=='recover' for k in PARTS) else
                    f'running · {running} workers, {finished} of 5 parts complete' if running else
                    'admitted' if any(jobs.get(k)=='admitted' for k in PARTS) else 'build and qualify')
    if KEY not in successful and 'REPAIR-bind' in jobs:
        jobs['REPAIR-bind']=jobs.get(KEY,'verify counterpart keys')
    local=sorted(set(active)&successful)
    for k in w.LEADS:
        if k in successful and 'CHECK16-'+k not in successful:
            verified(k)
    paired={}
    if file:
        for unit in w.BINDS:
            if unit not in successful:
                continue
            rec=verified(unit)
            if unit=='REPAIR-bind':
                repair=verified(KEY)
                rec['correction']=repair['terminal_sha256']
                rec['completed']=repair['completed']
                rec['data']['rows']=[x for x in rec['data']['rows'] if not x['field'].startswith('awry.')]+repair['data']['rows']
            publish_local(unit,rec)
        for unit in w.CALS:
            if unit in successful:
                register_bank(unit,verified(unit))
        paired=week16_pairs.file_pairs(successful,verified,TERMS)
        if 'PERSON-0076' in successful:
            register_bayer(verified('PERSON-0076'))
        if 'PERSON-seamless' in successful:
            register_seamless(verified('PERSON-seamless'))
        if 'SPEECH-2' in successful:
            register_speech_rank(verified('SPEECH-2'))
        if 'SPEECH-3' in successful:
            register_anxiety(verified('SPEECH-3'))
        if 'WASH-2b' in successful:
            register_wash_2b(verified('WASH-2b'))
        if 'WASH-2c' in successful:
            register_wash_2c(verified('WASH-2c'))
        if 'WASH-3' in successful:
            register_spatial(verified('WASH-3'))
        if 'ROOM-meetings' in successful:
            register_meetings(verified('ROOM-meetings'))
        if 'REPAIR-1' in successful:
            register_repair(verified('REPAIR-1'))
        from tools import week16_r46_reports as r46
        for unit in w.WHILE_CANDOR:
            if unit in successful:
                r46.register(unit,verified(unit))
        from tools import week16_reserve_reports as reserve
        for unit in w.BEFORE_ATTENTION:
            if unit in successful:
                reserve.register(unit,verified(unit))
        rr.build()
        rr.build(check=True)
        index.build()
    reports=[u for u in local if (rr.OUT/('W16-'+u+'.md')).is_file()]
    published,proof=published_reports(reports)
    if not file:
        current=week16_pairs.file_pairs(successful,verified,TERMS,write=False)
        paired={k:v for k,v in current.items() if k in reports and 'CHECK16-'+k in reports}
    n=len(active)
    hold=candor_input_hold() if 'SPEECH-candor' not in jobs and w.HOLM in successful else None
    acoustic=acoustic_clearance() if hold else None
    dry=reserve_drained(active,reports,hold)
    queue_line='The work list is open.'
    if dry:
        pacific=dry.astimezone(ZoneInfo('America/Los_Angeles'))
        queue_line=(f'The ready list emptied on {pacific:%d %B %Y} at {pacific:%H:%M:%S.%f} Pacific '
                    f'({dry:%H:%M:%S.%f} UTC). Week 16 remains open for CANDOR.')
    lines=['# Week 16 · Human evidence','',
       f'{queue_line} {len(local)} of {n} units have verified local terminals ({len(local)/n:.1%}). '
       f'{len(reports)} reports are on disk. {len(published)} have matching GitHub verification receipts at assembly.','',
       '## Six protected comparisons','',
       'All six positions remain in Holm. An unsupported contrast has tail share one. The support checks below do not compare outcomes.','',
       '| Lead | Qualification | Independent implementation |','|---|---|---|']
    held={r['unit'] for r in verified(w.HOLM)['data']['rows'] if not r['eligible']} if w.HOLM in successful else set()
    for k in w.LEADS:
        note='Requires its synthetic controls and independent replay'
        if k=='PERSON-2' and (w.RAW/'W16-PERSON-2'/'FAILED.json').exists():
            note='No scheduled prompt numbers. The consecutive-answer description awaits independent replay.'
        if k=='WASH-1' and 'WASH-bind' in successful:
            rows=verified('WASH-bind')['data']['rows']
            if next(r['groups'] for r in rows if r['field']=='0014.five_both')<12:
                note='Below the registered stable-state support floor. Transition codes stay separate.'
        if k=='ROOM-1' and 'ROOM-bind' in successful:
            note='Private pre-discussion selections not documented. Do not substitute the solution tracker.'
        if k=='SPEECH-1' and 'SPEECH-cal' in reports and not verified('SPEECH-cal')['data']['qualified']:
            note='Recovery screen failed. Recount the connected components and verify the screen independently.'
        if k=='WASH-2a' and 'WASH-2-cal' in reports and not verified('WASH-2-cal')['data']['qualified']:
            note='Shared bank failed. Verify the film arm separately and withhold confirmation.'
        summary=paired.get(k,note)
        if k in paired and k not in ('PERSON-1','PERSON-2') and 'Matched independent replay' in summary:
            reason={'WASH-1':'Too few patients met the stable-state rule.',
                    'WASH-2a':'The shared calibration failed.',
                    'ROOM-1':'No private initial selections were documented.',
                    'SPEECH-1':'The detector failed its recovery test.'}
            if 'ineligible' in summary or k in held:
                summary=reason[k]+' Both readers agreed. The test stays at one.'
        lines.append(f'| W16-{k} | {summary} | W16-CHECK16-{k} |')
    if 'PERSON-0076' in reports:
        lines+=['','## Interaction diary','',
                'The [Bayer diary design](../design/stage-15/week16/PERSON_0076.md) compares three ratings across seven group sizes. '
                'The focus question went to different participants, so the two sets of answers cannot be paired.']
    if 'PERSON-seamless' in reports:
        lines+=['','## Conversation records','',
                'The [speaker study](../design/stage-15/week16/PERSON_SEAMLESS.md) distinguishes numeric scores '
                'from explicit nondisclosure, assigned prompt codes from speaker roles and response words from ratings.']
    if 'SPEECH-2' in reports:
        lines+=['','## Speech coverage','',
                'The [cross-view comparison](../design/stage-15/week16/SPEECH_2_RANK.md) keeps actors, speakers and '
                'connected groups together. Shared film raters link all films. Only calibrated methods may contribute.']
    if 'SPEECH-3' in reports:
        lines+=['','## Anxiety ratings','',
                'The [diary design](../design/stage-15/week16/SPEECH_3_DESCRIPTION.md) uses only shared questions to compare settings. '
                'The task questions have no social counterpart. The failed component screen remains binding.']
    if 'WASH-2b' in reports:
        lines+=['','## Hormones and repeated ratings','',
                'The [visit comparison](../design/stage-15/week16/WASH_2B.md) counts a sample once per person and date. '
                'Both session controls failed. The bounds describe these two sources and cannot establish equivalence.']
    if 'WASH-2c' in reports:
        lines+=['','## Daily ratings and overnight physiology','',
                'The [clock and support audit](../design/stage-15/week16/WASH_2C.md) keeps missed assessments '
                'out of the comparison. The paired coffee question lacks support. All case estimates stay local.']
    if 'WASH-3' in reports:
        lines+=['','## Spatial comparisons','',
                'The [atlas audit](../design/stage-15/week16/WASH_3.md) used public volumes. '
                'The independent reconstruction checked each eligible correlation and its spatial reference band. '
                'Failed field controls remain withheld. No private task measurements enter this comparison.']
    if 'ROOM-meetings' in reports:
        lines+=['','## Meeting participation','',
                'The [meeting comparison](../design/stage-15/week16/ROOM_MEETINGS.md) excludes tied starts '
                'from turn ordering. Repeated speakers link the ICSI meetings. The survival exercise supplies '
                'six four-person rooms. The speaker sequence cannot recover private agreement.']
    if 'REPAIR-1' in reports:
        lines+=['','## Opening replies','',
                'The [reply design](../design/stage-15/week16/REPAIR_1.md) keeps matched conversations, original posts and '
                'donation dialogues intact in each fold. A second solver checked all 25 estimates. '
                'The sources cannot isolate anger or resistance before a reply.']
    if DEEP in reports:
        lines+=['','## Expanded control checks','',read(rr.SPECS)['W16-'+DEEP]['basis'],
                'The six protected comparisons and all original qualification decisions remain unchanged.']
    lines+=['','## Source checks','',
        'See [the registration](../design/stage-15/week16/DESIGN.md) for the denominator and release rules. '
        'The conditional count includes only complete verified dependencies. '
        '[ConvoKit](https://convokit.cornell.edu/documentation/deli.html) describes a tracker that updates with submissions and mentions.',
        '', 'Diary 0057 uses 1 for interaction and 2 for a solitary activity. The zero in the commission does not occur. '
        'The [codebook audit](../design/stage-15/week10/TRD1_BINDING.md) and a fresh scan of the routing column agree. '
        'The [paired comparison plan](../design/stage-15/week16/WAVE2.md) records the interpretation and the independent checks.',
        '', ('The [December 23 instruction](../design/stage-15/week16/R46.md) allows the six named studies '
             'to proceed while CANDOR is pending. The [revised order](../design/stage-15/week16/RESERVE.md) '
             'also releases Costello and R1 through R4 in sequence. Verified promotions include '+', '.join('W16-'+k for k in ready)+'.'
             if ready else 'Conditional entries still await receipt verification.'),'']
    specs=read(rr.SPECS)
    for u in reports:
        k='W16-'+u
        lines.append(f'- [{k}](r48/{k}.md) · '+specs[k]['method'])
    lines+=['','## Row status','','| Unit | Family | Status | Check16 | Responsible owner |','|---|---|---|---|---|']
    prior=REPO/'.agent-state/work-coverage.json'
    r=read(prior)
    other=[x for x in r['work'] if not x['card'].startswith('W16-')]
    stamp=now()
    review=(datetime.fromisoformat(stamp)+timedelta(hours=8)).isoformat()
    for u in roster:
        owner='Sounding Line'
        status=jobs.get(u)
        inspected,next_check=stamp,review
        if u=='SPEECH-candor' and hold:
            status='blocked on [attention key and acoustic input](../design/stage-15/week16/SPEECH_CANDOR.md#input-check)'
            owner='Data Collection and Sounding Line'
            inspected=hold
            if acoustic:
                status='blocked on [attention response key](../design/stage-15/week16/SPEECH_CANDOR.md#input-check)'
                owner='Data Collection'
                inspected=acoustic
                hold=acoustic
            next_check=(datetime.fromisoformat(hold)+timedelta(hours=8)).isoformat()
        if not status and u not in active:
            owner='Ghost Scale' if 'ghost' in u else 'Data Collection'
            status='blocked on NS1.2' if 'ghost' in u else 'blocked on complete R46 promotion'
        if not status:
            dependency=next((k for k in w.parents(u) if k not in successful),None)
            status=('pending '+dependency if dependency else 'build and qualify')
        if u in (*w.PAIRS,*w.BEFORE_ATTENTION) and u not in successful:
            runner='week16_'+u.lower().replace('-','_')+'.py'
            if (REPO/'runners/drive/cards'/runner).is_file() and status.startswith('pending '):
                status='Built, '+status
        status,state=coverage_status(u,status,successful,reports,published)
        if (w.RAW/('W16-'+u)/'FORECAST.json').exists():
            status+=' · investigate tenfold projection'
        pair=('CHECK16-'+u if u in w.LEADS else u[8:] if u in w.PAIRS else '—')
        family=u.removeprefix('CHECK16-').split('-')[0]
        lines.append(f'| W16-{u} | {family} | {status} | {pair} | {owner} |')
        other.append(dict(card='W16-'+u,state=state,operator=owner,evidence=status+' · WEEK16_RETURN.md',
                          last_inspection=inspected,review_by=next_check,host='local'))
    ops=['# Week 16 execution','', 'CPU accounting includes failed attempts. Supervision and verification are recorded separately. '
        'There is no closing time, stop ladder or CPU ceiling.','',
        '| Attempt | CPU seconds | Terminal |','|---|---:|---|']
    for attempt,cpu in costs.items():
        terminal='Complete' if attempt in done else 'Failed'
        ops.append(f'| {attempt} | {cpu:.4f} | {terminal} |')
    overhead=sum(read(x)['cpu_seconds'] for x in (w.STATE/'overhead').glob('*.json'))
    ops+=['',f'Execution CPU seconds total {sum(costs.values()):.4f}. Supervision and verification CPU seconds total {overhead:.4f}.',
          '', 'The initial REPAIR reader passed a set to a vector interface. The retry counted speakers but mistook reciprocal references for shared pair IDs. The additional counterpart check supersedes that field only.',
          '', 'The planning target is 360 CPU-hours. Only timed and qualified work counts toward it. Untimed builds remain a coverage deficit.']
    if (w.RAW/'W16-WASH-urai'/'FAILED.json').exists():
        ops+=['', 'The first Urai run refused nonpositive response times before fitting. '
              'The [retry](../../../docs/design/stage-15/week16/WASH-urai.md#response-clock-qualification) '
              'kept original adjacency and required two positive times. Retain both charges.']
    if set(w.WHILE_CANDOR)<=successful:
        ops+=['', 'The [six authorized studies](../../../docs/design/stage-15/week16/R46.md) '
              'completed in order while the CANDOR source request stayed open. A changed handoff '
              'stopped the initial source check before reservation. Revalidation added Costello '
              'to the roster. The [next instruction](../../../docs/design/stage-15/week16/RESERVE.md) '
              'allows Costello and R1 through R4 to proceed before CANDOR.']
    if (w.RAW/'W16-R2-WASH-diurnal-atus'/'FAILED.json').is_file():
        ops+=['','R2 completed the diary checkpoint and stopped on a floating-point sampling frequency '
              'in the first film slice. The retry checks for exactly 1000 Hz before converting to an '
              'integer index. A two-clock regression test passed. Both attempts remain charged.']
    if (w.RAW/'W16-R3-SPEECH-chunk-overwriting'/'FAILED.json').is_file():
        ops+=['','R3 stopped before replay because 1,447 local files did not equal 1,445 registered '
              'sessions. All original hashes and registered event counts matched. The '
              '[retry](../../../docs/design/stage-15/week16/R3-SPEECH-chunk-overwriting.md) '
              'keeps the prior two exclusions and the complete writer roster.']
    if (w.RAW/'W16-R3-SPEECH-chunk-overwriting-repair1'/'FAILED.json').is_file():
        ops+=['','The first R3 retry refused a non-text insertion. The second uses the existing '
              '1,399-session timing roster across 61 writers, with original digests and event counts. '
              'No object was converted to text. Retain all attempts.']
    if any(k in jobs for k in PARTS):
        ops+=['','[R4](../../../docs/design/stage-15/week16/R4-DEEP-BANKS.md) partitions the six '
              'passing banks by panel ordinal across five ordinary CPU slots. Part zero also replays '
              'the history discrepancy. All charged parts and the join count as one roster unit.']
        if DEEP in reports:
            recovery_files=[w.completed(k)/'RECOVERY.json' for k in PARTS]
            parts=[read(p) for p in recovery_files if p.is_file()]
            seconds=sum(v for k,v in costs.items() if k.startswith('W16-'+DEEP))
            ops+=['',f'The [R4 recovery](../../../docs/design/stage-15/week16/R4_RECOVERY.md) reused '
                  f'{sum(x["prefix"] for x in parts):,} verified checkpoints across {len(parts)} interrupted partitions. '
                  f'The retries reproduced the original optimizer refusals on the same panels and used '
                  f'{sum(x["refinements"] for x in parts)} training refinements under both derivative checks. '
                  f'The original attempts, retries and combined replay used {seconds:,.4f} CPU seconds. '
                  'The join checked all 4,800 additional panels, the original 1,200 and the five history folds.']
            if dry:
                ops+=['',queue_line]
        elif any((w.RAW/('W16-'+k)/'FAILED.json').exists() for k in PARTS):
            ops+=['','The [R4 recovery](../../../docs/design/stage-15/week16/R4_RECOVERY.md) retained '
                  '807 and 814 checkpoints in parts four and two. Both reduced fits reproduced line search '
                  'failures. Training-only refinement passed both derivative checks on the same panels. '
                  'The five parts and every retry must reconcile before the joined report can land.']
    if (w.RAW/'W16-SPEECH-2'/'FAILED.json').exists():
        ops+=['', 'SPEECH-2 stopped before the first acted fit. The '
              '[format audit](../../../docs/design/stage-15/week16/SPEECH_2_RANK.md#acted-recording-layout-correction) '
              'confirmed that every stereo recording carries two identical copies. The retry accepts this '
              'layout only after checking every sample for equality. Each attempt retains its own charge.']
    if (w.RAW/'W16-SPEECH-2-repair1'/'FAILED.json').exists():
        ops+=['', 'The first SPEECH-2 retry reached the paired archive and stopped on the integer full-scale check. '
              'The [float audit](../../../docs/design/stage-15/week16/SPEECH_2_RANK.md#paired-recording-format-correction) '
              'checked all paired headers and every floating-point member. The second retry preserves original levels, '
              'rechecks both channels in the authenticated edition and repeats all comparisons.']
    if (w.RAW/'W16-SPEECH-3-cal'/'FAILED.json').exists():
        ops+=['', 'The first SPEECH-3 calibration stopped on a line-search failure after 97 complete panels. '
              'The [recovery protocol](../../../docs/design/stage-15/week16/SPEECH_3_RECOVERY.md) '
              'keeps every panel and charges the failed attempt separately. '
                'The same training fit passed both gradient checks during verification. ']
        if 'SPEECH-3-cal' in successful:
            ops[-1]+='All 200 panels replayed across three arms.'
            if not verified('SPEECH-3-cal')['data']['qualified']:
                ops[-1]+=' The failed control prevents interpreting the affected mixture.'
        else:
            ops[-1]+='The calibration still requires 200 complete panels per arm and an exact replay.'
    if (w.RAW/'W16-PERSON-2'/'FAILED.json').exists():
        ops+=['','The original PERSON-2 attempt stopped before fitting. The reader expected a scheduled '
              'prompt number that the provider omits throughout. Keep the original charge. '
              'The [clock audit](../../../docs/design/stage-15/week16/PERSON_2_CLOCK.md) '
              'limits the answered-prompt comparison to description and preserves the protected slot at one.']
        if (w.RAW/'W16-PERSON-2-repair2'/'FAILED.json').exists():
            ops+=['','The first two clock retries stopped during the baseline fits, before any rotation. '
                  'The second reproduced an excessive derivative after nominal convergence. '
                  'Synthetic checks traced a discrepancy to the moving quadrature points. '
                  'The two corrected derivatives match central differences across twelve constructed cases '
                  'without changing the likelihood, threshold, folds or seeds. Preserve all three charges.']
        if 'PERSON-2' in successful:
            diary=w.completed('PERSON-2')
            marker=read(diary/'ROTATIONS.json')
            require(marker['finished']==marker['required']==200 and
                    {f'cell-rotation-{i:03d}.json' for i in range(200)}<=read(diary/'CHECKS.json')['files'].keys(),
                    'Incomplete diary rotation record')
            ops+=['','The corrected primary completed all 200 rotations. Its block and terminal receipts '
                  'refer to one execution charge. A paired report requires agreement with the independent replay.']
        lines+=['','## Diary timing','',
                'Diary 0057 supplies no scheduled prompt numbers. The registered lag is unsupported. '
                'A [separate comparison](../design/stage-15/week16/PERSON_2_CLOCK.md) uses consecutive '
                'recorded answers for description only. The protected position stays at one.']
    lines+=['','## Measured calibration timings','','| Bank | Warm CPU seconds per panel | Projected CPU minutes for 200 |','|---|---:|---:|']
    for u in w.CALS:
        p=next(iter(w.RAW.glob('W16-'+u+'*/PILOT.json')),None)
        if p:
            t=read(p)
            lines.append(f"| W16-{u} | {t['cpu_per_panel']:.5f} | {t['cpu_forecast']/60:.3f} |")
        else:
            lines.append(f'| W16-{u} | Unmeasured | Pending |')
    if 'WASH-3-cal' in reports:
        source=w.completed('WASH-3-cal')
        spatial=[read(source/f'cell-{i:04d}.json')['result']['spatial'] for i in range(200)]
        require(all(type(x['naive_call'])==bool and x['naive_call']==(x['naive']<.05)
                    and x['call']==(x['point']<.05) for x in spatial),'Spatial audit mismatch')
        matched=sum(x['call'] for x in spatial)
        naive=sum(x['naive_call'] for x in spatial)
        require(matched==read(source/'RESULT.json')['rows'][0]['calls'],'Spatial count mismatch')
        lines+=['','## Spatial calibration cross-check','',
                f'On the same 200 synthetic pairs, the spatially matched test called {matched} pairs '
                f'and the simple parcel shuffle called {naive}. Only the matched test governs eligibility. '
                'This comparison measures how often a test reports a relationship between unrelated maps.']
    lines+=['','[Operations and attempts](../../results/phase_2_4_stage_15/WEEK16/OPS_LOG.md)']
    log='\n'.join(lines)
    for u in reports:
        require(log.count(f'(r48/W16-{u}.md)')==1,'Expected one report link for W16-'+u)
    for p,content in [(RETURN,lines),(w.PUB/'OPS_LOG.md',ops)]:
        p.write_text('\n'.join(content)+'\n',encoding='utf8',newline='\n')
    out=dict(r,at=stamp,active=True,campaign='W16',until=None,work=other)
    require(len(json.dumps(out).encode())<65000,'Coverage oversize')
    atomic(prior,out)
    atomic(w.STATE/'CURRENT.json',dict(at=stamp,roster_dry=bool(dry),dry_since=dry.isoformat() if dry else None,
        active=active,local=local,reports=reports,
        published=published,pending_publication=sorted(set(reports)-set(published)),
        publication=proof.get('commit'),publication_checked=proof.get('verified_at'),
        attempts=costs,overhead=overhead,return_sha256=filehash(RETURN)))
    print('Verified locally',len(local),'of',n,'reports',len(reports),'attempt CPU',sum(costs.values()))


if __name__=='__main__':
    build('--file' in sys.argv)
