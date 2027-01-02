"""Reconcile Week 22 receipts on W. Only registered pooled quantities can leave W.
Run python -m tools.week22_closeout after the authorized serial blocks.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path

from tools import week22_receipts as ops, week22_recovery_receipts as recovery, week22_qualification as pre
from runners.drive.cards import week22_tail_run, week22_keyed_run, week22_signed_run
from runners.drive.cards import week22_keyed as signed
from runners.stage14.common import REPO

check,sha,read=ops.check,ops.sha,ops.read
W,D,B=ops.W,ops.D,ops.BASE
FAILED={'ou-floor','bias-c1','r1-lane-0','r2-atlas','model-bri-key1'}
REPLACED={'model-bri','companion-bri','r2-atlas-repair1','check-bri','check22'}
TAGS=dict(c1='bias-c1-repair1',urai='bias-urai')
TAGS.update({k:k for k in signed.SUBSETS[4:]})


def result(tag):
    return read(W/tag/'RESULT.json')


def receipts():
    registry=read(ops.REG)
    prereq=read(B/'STAGE0_VERIFIED.json')
    candidates=read(B/'RESERVE_VERIFIED.json')['attempts']
    check(sha(ops.REG)==ops.HASH and registry['stage0_digest']==sha(B/'STAGE0_VERIFIED.json')
          and len(prereq['attempts'])==38 and len(candidates)==11,'Registration')
    seals={**prereq['attempts'],**candidates}
    chain=D/'serial02'
    check(sha(chain/'PLAN.json')=='1392e177737cc431a0fa33db9be2b37e5116b8289d2fed5931942807c8d3376e'
          and read(chain/'FAILED.json')['phase']=='r2-atlas'
          and all(sha(REPO/p)==v for p,v in read(chain/'PLAN.json')['pins'].items()),'Second serial')
    runs={1:'FAILED',2:'FAILED',3:'BLOCK_DONE',4:'FAILED',5:'BLOCK_DONE'}
    costs={}
    check({p.name for p in W.iterdir() if (p/'FAILED.json').exists()}==FAILED,'Failure scope')
    expected=set(seals)|{'r1-resume1','r1-lane-0','r2-atlas','model-bri-key1'}
    for module in (week22_tail_run,week22_signed_run,week22_keyed_run):
        root=module.OUT
        plan=read(root/'PLAN.json')
        check(plan==module.snapshot() and read(root/'OWNER.json')['plan']==sha(root/'PLAN.json'),'Run seal')
        if module==week22_signed_run:
            check(read(root/'FAILED.json')['failures']==['model-bri-key1'] and
                  not (W/'model-bri-key1/RESULT.json').exists(),'Premature guard')
            continue
        end=read(root/'BLOCK_DONE.json')
        check(end['plan']==sha(root/'PLAN.json') and not end['failures']
              and end['receipts']=={k:sha(W/k/'BLOCK_DONE.json') for k,v in plan['flow']},'Terminal seal')
        expected.update(end['receipts'])
    check(len(expected)==69 and expected=={p.name for p in W.iterdir() if (p/'OWNER.json').exists()},
          'Every counted attempt once')
    for tag in sorted(expected):
        digest,cpu=ops.attempt(tag,tag in FAILED)
        if tag in seals:
            prior=seals[tag]
            check(digest==prior['terminal'] and cpu==prior.get('cpu',prior.get('cpu_seconds')),'Prior CPU')
        costs[tag]=dict(cpu_seconds=cpu,terminal=digest,state='failed' if tag in FAILED else
                        'superseded' if tag in REPLACED else 'verified')
    check(sum(costs[t]['cpu_seconds'] for t in prereq['attempts'])==prereq['cpu_seconds'],'Qualification usage')
    deep=signed.tier
    sources=deep.deep.specs()
    check(len(sources)==22 and recovery.span(sources,True)==(39600,costs['r1-lane-0']['cpu_seconds']),'Prefix')
    depth=deep.audit()
    check(depth==read(signed.ATLAS_PATH/'R1.json') and
          signed.verify_predecessor()==result('check22-key2')['depth']==result('r2-atlas-key2')['audit'],'Depth audit')
    trials={f'serial{i:02d}':sha(D/f'serial{i:02d}'/(state+'.json')) for i,state in runs.items()}
    return dict(terminals=trials, workers=costs,total_cpu_seconds=sum(v['cpu_seconds'] for v in costs.values()),
                failed_attempt_cpu=sum(costs[t]['cpu_seconds'] for t in FAILED),cloud_usd=0),depth


def history():
    refs=read(W/'history-joint/REVIEW.json')['parameters']['references']
    prior=result('history-joint')['prior']
    pages,metadata,entries=pre.render()
    check(prior['clear'] and len(pages)==39 and all((pre.OUT/(name+'.md')).read_bytes()==v
          for name,v in pages.items()),'Previous reports')
    for name,digest in refs.items():
        p=REPO/name
        if name.endswith('studies.json'):
            check(sha(p)==digest,'Prior index')
            continue
        rows=p.read_bytes().splitlines(keepends=True)
        n=prior['ledger' if p.suffix=='.jsonl' else 'digest_lines']
        check(hashlib.sha256(b''.join(rows[:n])).hexdigest()==digest,'Changed prior release '+name)
        if p.suffix=='.jsonl':
            check([json.loads(r) for r in rows[n:n+39]]==entries,'Intervening releases')
            check(all(json.loads(r)['id'].startswith('S15-W22-')for r in rows[n+39:]),'Reassess history')
        else:
            check(all(b'W22-' in row for row in rows[n:] if b'](r48/' in row),'Review digest')
    forms=read(pre.DESIGN/'FORMS.json')
    check(forms['sources']==read(ops.REG)['eligible'] and forms['floor']==11 and forms['form']=='summary'
          and len(forms['sources'])==7,'Registered forms')
    sizes={}
    for k,v in forms['sources'].items():
        check(signed.q.authorize(k)==v,'Changed provenance')
        universe,old,proposed=signed.q.proof.groups(k)
        groups=list(proposed.values())
        counts=Counter(tuple(i in s for s in [*old,*groups]) for i in universe)
        check(min(counts.values())>=11 and signed.src.gate.strict(universe,old,groups)
              and all(signed.src.history(universe,[*old,*groups[:i],*groups[i+1:]],[item])
                      for i,item in enumerate(groups)),'Joint release '+k)
        sizes[k]={arm:len(rows) for arm,rows in proposed.items()}
    return sizes

def release():
    sizes=history()
    fees,depth=receipts()
    replays={}
    for tag in signed.SUBSETS:
        r=result(signed.check_tag(tag))
        check(r['source']==tag and r['draws']==2000 and r['maximum_error']<1e-12,'Replay '+tag)
        if tag in ('sun','bri'):
            check(r['rank_verified'] and r['permutations']==99,'Rank')
        replays[tag]=r['maximum_error']
    check(result('check-bri-key2')['atlas_checked'],'Atlas')
    model,extras={},{}
    for k in ('bri','sun'):
        suff=k+'-key2' if k=='bri' else k
        a=result('model-'+suff)['candidate']
        other=result('companion-'+suff)
        check(a['people']==sizes[k]['model'] and other['people']==sizes[k]['transfer']
              and other['angle']['people']==sizes[k]['angle'] and
              all(depth[p]['passed'] for p in (signed.q.proof.BASE[k],'ext-cross-'+k,'ext-angle-'+k)),
              'Cohort eligibility')
        model[k]=a
        extras[k]={key:other[key] for key in ('angle','people','transfer','draws')}
    atlas=result('r2-atlas-key2')
    check(atlas['people']==sizes['bri']['atlas'] and len(atlas['candidate'])==10 and
          all(len(line)==12 for line in atlas['candidate']),'Profile')
    atlas=dict(people=atlas['people'],columns=list(read(signed.KEY)['scales']),rows=signed.m.NAMES,
               pearson=atlas['candidate'])
    arms={}
    for label,tag in TAGS.items():
        r=result(tag)
        key=r['source']
        control=('decision-'+key if r['arm']=='bias' else 'layout-'+label)
        check(depth[control]['passed'] and r['people']==sizes[key][r['arm']]
              and r['draws']==2000 and len(r['names'])==len(r['candidate']),'Component coverage')
        arms[label]={x:r[x] for x in ('names','candidate','people','draws','trials','clips') if x in r}
    grid=result('r3-grid')['candidate']
    for name,table in grid.items():
        if isinstance(table,dict):
            n=len(arms[name.removeprefix('layout-')]['candidate'])
            check(all(len(table[a])==n for a in ('timing-energy','spectrum')),'Sensitivity')
    lead=result('check22-key2')
    check(lead==signed.reconcile({'parameters':{'family':read(ops.REG)['family']}}),'Holm')
    stats={x:lead[x] for x in ('family','probabilities','adjusted','architecture','maximum_error','unavailable')}
    stats.update(replays=replays,draws=2000,shams=99,threshold=1e-12)
    return dict(registration=ops.HASH,form='summary',classes=['P'],sizes=sizes,
                model=model,companions=extras,descriptions=arms,atlas=atlas,grid=grid,depth=depth,
                parity=stats), fees


def build():
    released,fees=release()
    report=B/'RELEASED.json'
    data=(json.dumps(released,indent=2,allow_nan=False)+'\n').encode()
    if not report.exists():
        with report.open('xb') as f:
            f.write(data)
    check(report.read_bytes()==data,'Pooled release changed')
    path=B/'RESERVE_VERIFIED.json'
    audit=read(path)
    status=dict(verified=True,complete=True,release='Pooled tables only',released_sha256=sha(report),
                at=read(D/'serial05/BLOCK_DONE.json')['at'],spend=0,accounting=fees,
                R1=dict(added=39600,prior_prefix=4400,panels_per_prefix=2000,streams=22,
                        reused=26600,continued=13000,duplicates=0,verification=sha(signed.ATLAS_PATH/'R1.json')),
                R2='Signed common ESCS profile only',R3='Speaker feature sets only',R4='Eight rebuilds plus atlas',
                CHECK22=released['parity'],scope='Eligible Week 22 reserves only. W20 synthesis pending.')
    if 'accounting' not in audit:
        audit['predecessor']={k:audit[k] for k in status if k in audit}
        audit.update(status)
        path.write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n', encoding='utf8', newline='\n')
    check(all(read(path)[k]==v for k,v in status.items()),'Verification drift')
    print('Verified',len(fees['workers']),'attempts',fees['total_cpu_seconds'],'worker CPU seconds',sha(report))


if __name__=='__main__':
    build()
