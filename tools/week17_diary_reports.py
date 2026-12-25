"""File the two diary pairs from the original receipts and disclosure decisions.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: an eligible component cannot replace a held
index in either direction. Do not choose a source using its effect.
Verdict bands per arm, exhaustive: refuse any unmatched gate, subgroup,
receipt or independent comparison. Preserve withheld cells and the original
six positions. Distinguish the already released inventory from an effect.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import time
from runners.drive.cards import week17 as w, week17_gate as gate, week17_check_holm as family
from runners.drive.cards import week17_diary_disclosure as diary, week17_joint_records as auth
from runners.drive.cards import week17_play_support as play, week17_play_history as history
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import filehash, freeze, read, now
from runners.stage9.process_identity import is_same_live_process
from tools import week17_reports as common, week17_return as ret
from tools import week17_batch_reports as reports, r48_reports as rr
from tools.week11_reports import field


def finished(k):
    d,t,_ = gate.authenticated(k)
    meta,raw = common.proof(k)
    r = read(d/'RESERVATION.json')
    root = w.STATE/'blocks'/r['block']
    plan,end = read(root/'PLAN.json'),read(root/'BLOCK_DONE.json')
    start=read(d/'START.json')
    require(end['block']==root.name and end['plan']==filehash(root/'PLAN.json')
            and end['states']['W17-'+k]=='complete' and r['review'] in plan['items']
            and start['review']==r['review'] and start['reservation_sha256']==filehash(d/'RESERVATION.json')
            and start['threads']==1 and start['gear']==2
            and not is_same_live_process(read(d/'CHILD.json')['native'])
            and read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0
            and read(d/'CHECKS.json')['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
            'Unverified diary pair')
    for kind in ('result','checks','cost'):
        if kind+'_sha256' in t:
            require(t[kind+'_sha256']==filehash(d/(kind.upper()+'.json')), 'Changed terminal')
    if d.name.endswith('-repair1'):
        f = w.RAW/('W17-'+k)
        require(k=='CHECK17-NONFUNG-1' and read(f/'FAILED.json')['cost_sha256']==filehash(f/'COST.json')
                and read(f/'COST.json')['usage_sha256']==filehash(f/'EXECUTE_JOB_USAGE.json'),
                'Original retry charge')
    meta.update(block_sha256=filehash(root/'BLOCK_DONE.json'))
    return meta,raw


def verified(lead):
    require(lead in ('SOCIAL-2','NONFUNG-1') and ret.publication(w.HOLM)
            and gate.barrier()[lead]['passed'], 'Review control decision')
    pair=(lead,'CHECK17-'+lead)
    records={k:finished(k) for k in pair}
    a,b=[records[k][1]['primary'] for k in pair]
    family.pair(lead,a,b)
    if lead=='SOCIAL-2':
        for k,module in zip(pair,(play.main,play.other),strict=True):
            d,t,_=gate.authenticated(k)
            require(module.assemble('W17-'+k,d,t['review'],True)==records[k][1], 'Changed PLAY receipt')
    require(a['status']==('estimated' if lead=='SOCIAL-2' else 'unsupported'),
            'Review protected decision')
    correction=read(gate.authenticated(w.HOLM)[0]/'RESULT.json')['rows']
    require(len(correction)==6 and {r['lead'] for r in correction}==set(w.LEADS),
            'Changed correction family')
    return records


def checkpoint(module):
    d=auth.engineering(module.UNIT)
    token=read(d/'COMPLETE.json')['review']
    require(module.assemble(module.UNIT,d,token,True)==read(d/'RESULT.json')
            and not is_same_live_process(read(d/'CHILD.json')['native']), 'Changed support audit')
    return read(d/'cell-support.json')


def inventory(bind,labels):
    require(ret.publication(bind), 'Inventory has no publication proof')
    with (rr.OUT/('W17-'+bind+'.csv')).open(encoding='utf8',newline='') as stream:
        table={r['quantity']:r for r in csv.DictReader(stream)}
    rows=[]
    for label in labels:
        r=table[label]
        require(r['reading']=='support' and r['unit'] in ('people','couples')
                and float(r['estimate'])==int(r['size'])>=11 and int(r['observations'])>=int(r['size']),
                'Earlier count changed')
        rows.append(field('Source inventory only · '+label,r['estimate'],r['size'],
                          obs=r['observations'],unit=r['unit'],kind='support'))
    return rows


def bundle(meta,item):
    scope,spec,rows=item
    buf=io.StringIO()
    writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    payload=buf.getvalue().encode('utf8')
    record=dict(meta,scope=scope,disposition=spec['verdict'],released_rows=len(rows),
                table_sha256=hashlib.sha256(payload).hexdigest())
    return record,spec,payload


def diary_scope(items):
    require(len(items)==24 and len({tuple(v['key']) for v in items})==24
            and {v['status'] for v in items}=={'suppress'},'Reopen descriptive review')


def nonfung():
    records=verified('NONFUNG-1')
    diary_scope(checkpoint(diary)['rows'])
    table=inventory('NONFUNG-bind',['Gaming diary before linking','Diarists with adjacent study days',
                                     'Daily hassles','Daily needs records'])
    out={}
    for k,(meta,_) in records.items():
        check=k.startswith('CHECK17-')
        out[k]=bundle(meta,reports.card(k,'replay' if check else 'support',
            'Does a second implementation reproduce the limits of the cross-domain comparison?' if check else
            'Can relief in one area substitute for relief in another?',
            'Relief in an unrelated area should have little effect on the next need rating after accounting for mood and the prior rating.',
            'OpenESM prompt and gaming diaries, the couples diary of daily hassles and the Neubauer daily needs study under the archived terms.',
            'These are earlier [source counts](W17-NONFUNG-bind.md), including observations before any outcome filter. The two gaming rows overlap. The table supplies no fitted sample size.',
            ('Independently reconstruct the next occasion in time order, compare eligible groups, held folds and all paired draws. ' if check else
             'Construct the next occasion before considering missing items. Hold out people or couples together. ') +
            'The full index requires separate domains and two mood controls. For narrower descriptions use training scales, adjust within person and resample whole groups 2,000 times. See the [measurement record](../../design/stage-15/week17/NONFUNG_KEYS.md).',
            'Unsupported',
            'The four diaries did not support the full registered index. The same position remains in the six-test correction. Both implementations matched on the separate descriptions.',
            'No conclusion about substitution or its absence follows. The narrower descriptions cannot replace the protected comparison.',
            'The [membership screen](../../design/stage-15/week17/DIARY_DISCLOSURE.md) withheld all descriptions. Each candidate would leave a nonempty group below eleven after accounting for earlier releases. An eligible reporting population would have to preserve the registered grouping and every historical partition.',
            'Source inventory only · protected index unsupported, descriptions withheld',table))
    return out



def play_scope(data, identity, witness):
    require(data==[dict(source='0076',carry=True,attenuation=True,joint=True,components=True),
                   dict(source='0057',carry=False,attenuation=None,joint=False,components=False),
                   dict(source='0075',carry=False,attenuation=None,joint=False,components=False)]
            and identity==dict(carry='distinct',attenuation='identical')
            and witness=='small split','Reopen PLAY release review')


def social():
    from runners.drive.cards import week17_play_size as size
    records=verified('SOCIAL-2')
    play_scope(checkpoint(play)['data'],checkpoint(history)['data'],checkpoint(size)['data'])
    earlier=inventory('SOCIAL-bind',['Social diary with ordered responses'])
    source=records['SOCIAL-2'][1]
    term,=[row for row in source['rows'] if row['component']=='attenuation']
    support=source['primary']['support'][0][-1]
    require(support['people']==174 and support['rows']>=174 and term['lower']<term['upper'],
            'Review earlier interaction roster')
    released=field('Concurrent playfulness by desire for company',term['estimate'],support['people'],
                   term['lower'],term['upper'],obs=support['rows'])
    relation=('above zero' if term['lower']>0 else 'below zero' if term['upper']<0 else 'consistent with zero')
    out={}
    for k,(meta,_) in records.items():
        check=k.startswith('CHECK17-')
        out[k]=bundle(meta,reports.card(k,'replay' if check else 'descriptive',
            'Can a separate diary reader reproduce the registered play comparison?' if check else
            'Does play change the link between wanting company and reporting meaning?',
            'Playfulness should weaken the concurrent link between desire for company and meaning. Benefits of play might persist into the next less playful occasion.',
            'OpenESM diaries 0076, 0057 and 0075 under the archived research terms. The concurrent result uses the interaction diary 0076, released under CC BY 4.0.',
            ('Only the earlier [source inventory](W17-SOCIAL-bind.md) is repeated here. Its observations count ordered responses. There is no second estimate of the concurrent term in the saved verification table.' if check else
             'People count distinct contributors to the interaction term. Observations count complete concurrent reports. A [membership check](../../design/stage-15/week17/PLAY_HISTORY.md) reproduced the earlier public interaction group exactly.'),
            ('Walk prompts in clock order and use a separate linear algebra implementation. Compare eligibility, resampling groups and the protected comparison with the original reader. ' if check else
             'The coefficient gives the change in the slope of standardized meaning on standardized desire for company per standard deviation of playfulness. Account for person, both main effects, cubic pleasantness and squared desire. Brackets span the central 95% of 2,000 whole-person resamples with nuisance terms fixed. ') +
            'The [registered comparison](../../design/stage-15/week17/PLAY.md) also requires transitions to a less playful prompt or a non-gaming day.',
            'Check complete' if check else 'Descriptive',
            ('Both readers agreed on the transition fingerprints, contributor sets and protected calculation. The earlier inventory supplies no independent replication.' if check else
             'The concurrent interaction interval is '+relation+'. The protected comparison across three diaries remains withheld.'),
            'Wanting company can reflect unmet need. The concurrent relationship cannot establish a lasting effect of play. The original six-test correction remains in force.',
            'The [joint diary check](../../design/stage-15/week17/PLAY_SUPPORT.md) and [prior interaction groups](../../design/stage-15/week17/PLAY_SIZE.md) rule out the carry estimates and any combined value. A released population would have to leave at least eleven people in every nonempty intersection and complement.',
            'Verification only · earlier source inventory' if check else 'Partial · concurrent interaction only',
            earlier if check else [released]))
    return out


def all_reports():
    return {**nonfung(),**social()}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepare',action='store_true')
    args=parser.parse_args()
    try:
        docs=all_reports()
        if args.prepare:
            reports.prepare(docs)
        print('Verified both original pairs and release scopes.')
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Paired diary filing check',cpu_seconds=time.process_time()))
