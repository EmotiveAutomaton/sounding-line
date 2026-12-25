"""Project the signed speech interval hold, without copying any fitted human value.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a whole bank of identical
predictions can suggest false precision. Under the alternative a different
participant join can erase a gain. Require both readers and the fit audit.
Verdict bands per arm, exhaustive: stop on changed signatures or data,
file only the reproduced hold, never award a reading for this comparison.
"""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
import time

from runners.drive.cards import week17 as w,week17_gate as gate
from runners.drive.cards import week17_voice_diagnostic as audit,week17_family_review as family
from runners.drive.cards import week17_joint_records as auth
from runners.drive.cards.week15 import digest,require
from runners.stage14.common import filehash,freeze,now,read
from runners.stage9.process_identity import is_same_live_process
from tools import week17_reports as common,week17_return as ret
from tools import week17_batch_reports as reports,r48_reports as rr
from tools.week11_reports import field

PAIR=['DERIVE-1','CHECK17-DERIVE-1']


def prospective(plan,original):
    """Stage 3 signed its prospective source reviews before it had job receipts."""
    require(plan['approval']==digest(original) and original['keys']==PAIR and
            original['gear']==2 and original['ceiling'] is None and
            [r['unit'] for r in original['reviews']]==PAIR and
            [r['unit'] for r in plan['items']]==['W17-'+k for k in PAIR],
            'Changed Stage 3 pair or approval')


def verify_pair():
    base=w.completed(PAIR[0])
    directory=w.STATE/'blocks'/read(base/'RESERVATION.json')['block']
    plan=read(directory/'PLAN.json')
    terminal=directory/'BLOCK_DONE.json'
    key=plan['approval']
    require(len(key)==64 and all(z in '0123456789abcdef' for z in key),'Approval name')
    root=w.STATE/'stage3'
    original=read(root/(key+'.json'))
    prospective(plan,original)
    end=read(terminal)
    exits=list(root.glob(key+'*-exit.json'))
    require(len(exits)==1 and exits[0].name==key+'-joined-exit.json','Unexpected recovery identity')
    exit_record=read(exits[0])
    from tools import week17_rejoin as joined
    require(exit_record['monitor']==filehash(Path(joined.__file__)) and
            exit_record['approval']==key and exit_record['keys']==PAIR and not exit_record['hold_only'],
            'Different joined monitor or key')
    status=read(directory/'STATUS.json')
    require(status['native']==exit_record['native'] and status['states']==end['states']
            and not list(root.glob(key+'-joined*hold.json')),'Recovered source drift')
    require(original['owner']==read(w.STATE/'T0.json')['owner'] and
            list(original['prerequisites'])==list(w.CALS) and
            plan['design']==filehash(w.DESIGN/'STAGE3.md') and
            not (root/(key+'-hold.json')).exists() and not list(directory.glob('*hold*')) and
            end['block']==directory.name and end['plan']==filehash(directory/'PLAN.json') and
            end['states']==exit_record['states']==dict.fromkeys(['W17-'+q for q in PAIR],'complete')
            and not is_same_live_process(exit_record['native']),'Invalid Stage 3 receipt')
    meta={}
    for k,item,expected,op in zip(PAIR,plan['items'],original['reviews'],(audit.main,audit.check),strict=True):
        p,_,_=gate.authenticated(k)
        record,data=common.proof(k)
        r=read(p/'RESERVATION.json')
        start=read(p/'START.json')
        ticket=read(w.STATE/'reviews'/item['review'])
        usage=read(p/'EXECUTE_JOB_USAGE.json')
        require(r['block']==directory.name and r['review']==start['review']==item and
                item['unit']==r['unit']==start['card']==data['unit']=='W17-'+k and
                item['attempt']==p.name and start['reservation_sha256']==filehash(p/'RESERVATION.json')
                and start['gear']==2 and start['threads']==1 and start['native']==exit_record['native']
                and not is_same_live_process(read(p/'CHILD.json')['native'])
                and usage['cpu_seconds']==record['cpu_seconds'] and usage['exit_code']==0,
                'Changed worker or usage')
        require(ticket['fixture']==expected['fixture'] and
                all(ticket['pins'].get(path)==h for path,h in expected['sources'].items())
                and all(filehash(Path(path))==h for path,h in ticket['pins'].items())
                and read(p/'CHECKS.json')['files']=={f.name:filehash(f) for f in p.glob('cell-*.json')}
                and op.assemble('W17-'+k,p,item['hash'],replay=True)==data,'Changed paired replay')
        meta[k]=dict(record,block_sha256=filehash(terminal))
    probe=auth.engineering(audit.UNIT)
    review=read(probe/'COMPLETE.json')['review']
    require(audit.assemble(audit.UNIT,probe,review,True)==read(probe/'RESULT.json'),'Fit audit')
    partners=family.voice_disposition(audit.original(),read(probe/'cell-fit.json'))
    matched=family.verified_pairs()
    require(matched[PAIR[0]]==partners and all(z['status']=='unsupported' for z in partners),
            'Earlier voice decision changed')
    _,_,holm=reports.receipt(w.HOLM,[w.HOLM])
    require(family.adjudicate(matched)==holm['rows'] and len(holm['rows'])==6,'Family review')
    row,=[r for r in holm['rows'] if r['lead']==PAIR[0]]
    require(row['status']=='unsupported' and row['tail']==row['adjusted']==1,'Position changed')
    return meta


def released():
    """Only pre-existing public inventory rows and a published family control enter the CSV."""
    tables={}
    for k in ('DERIVE-bind',w.HOLM):
        require(ret.publication(k),'Missing earlier release')
        with (rr.OUT/('W17-'+k+'.csv')).open(encoding='utf8',newline='') as fp:
            tables[k]=list(csv.DictReader(fp))
    control,=[r for r in tables[w.HOLM] if r['quantity']=='DERIVE-1 · Holm value (unsupported)']
    require(control['unit']=='tests' and control['size']=='6' and float(control['estimate'])==1
            and control['reading']=='control','Prior control changed')
    rows=[field('Assigned Holm value for the unsupported position',control['estimate'],
                control['size'],kind='control',unit='tests')]
    for name in ('Self-descriptions','Observer descriptions'):
        row,=[r for r in tables['DERIVE-bind'] if r['quantity']==name+' with complete side manifests']
        require(row['reading']=='support' and row['unit']=='people' and int(row['size'])>=11
                and row['size']==row['estimate'] and int(row['observations'])>=int(row['size']),'Inventory')
        rows.append(field('Source inventory only · '+name.lower(),row['estimate'],
                          row['size'],obs=row['observations'],unit='people',kind='support'))
    return rows


def projection(k,rows):
    require(k in PAIR,'Unregistered report')
    independent=k==PAIR[1]
    return reports.card(k,'replay' if independent else 'support',
        'Can an independent reconstruction verify the speech comparison?' if independent else
        'Does a speaker’s voice help predict self-description beyond the transcript?',
        'Adding voice to words should improve prediction in new groups of speakers. '+
        ('A second implementation should reproduce the comparison.' if independent else
         'The expected advantage was larger for especially polite speech.'),
        'Seamless Interaction under CC BY-NC 4.0. Inventory counts below come from the published source check.',
        'Observations count recording sides with matching files. The fitted sample size remains withheld.' if independent else
        'Observations count recording sides with matching files. Neither inventory row counts the final analysis sample.',
        ('Reconstruct the speaker and partner links, training groups and paired resamples independently. ' if independent else
         'Compare transcript predictions with predictions that also use voice. Hold linked speakers and partners together. ')+
        'Choose separate penalties inside training and compare both fits on the same residual scale. The table repeats one family assignment shared by both reports.',
        'Unsupported',
        'Both implementations reproduced a collapsed interval. The family correction retained this comparison without treating it as evidence.',
        'The comparison cannot establish whether voice adds information. The separate CANDOR study is outside this decision.',
        'The [fit audit](../../design/stage-15/week17/VOICE_FIT_AUDIT.md) withholds the human estimates. '+
        ('The verification supplies no independent effect or additional test.' if independent else
         'This includes the original split, polite speech, single-cue, word-only and observer comparisons.')+
        ' A new eligible test needs a noncollapsed interval and verified contributor groups. No replacement test enters this family.',
        'Human estimates withheld · interval collapsed',rows)


def bundle():
    records=verify_pair()
    rows=released()
    result={}
    for k in PAIR:
        scope,spec,table=projection(k,rows[:2] if k==PAIR[1] else rows)
        buf=io.StringIO()
        writer=csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
        payload=buf.getvalue().encode('utf8')
        record=dict(records[k],scope=scope,table_sha256=sha256(payload).hexdigest(),
                    disposition=spec['verdict'],released_rows=len(table))
        result[k]=record,spec,payload
    return result


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--prepare',action='store_true')
    args=cli.parse_args()
    try:
        docs=bundle()
        if args.prepare:
            reports.prepare(docs)
        print('Reproduced paired hold with public inventory and family control only.')
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Voice interval report verification',cpu_seconds=time.process_time()))
