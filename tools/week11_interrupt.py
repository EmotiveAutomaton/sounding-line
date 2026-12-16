"""Reviewed aggregate releases and live inventory for the December 16 interrupt."""
from pathlib import Path
from runners.stage14.common import filehash,read
from tools import week11_reports as r, week11_queue as q, r48_reports as rr

UNITS=['AQ2-bind','AQ2-all','AQ3-bind','AQ2-clean','AQ2-other','AQ3-next']
FIRST='criticised_less_ignored'
OTHER='criticised_less_sidelined'


def actual(u):
    return ('U28-' if u.startswith('AQ2-') else 'U31-')+u


def label(s):
    return s.removeprefix('int_').removeprefix('status_').replace('_',' ')


def inventory(ready,published):
    lines=['## December 16 · Next interactions and activities','',
           'The [interrupt](../design/stage-15/week11/INTERRUPT_2026-12-16.md) uses AQ2 and AQ3 as the report IDs. '
           'The existing U28 diary and U31 time-use queues meter them separately under the Week 11 ceiling. '
           'The [handoff](../design/stage-15/week11/THEORY_HANDOFF_2026-12-16_ADDENDUM.md) assigns the simulation to a different project.',
           '', '| Unit | State | Report or owner |','|---|---|---|']
    rows=[]
    for u in UNITS:
        ident=actual(u)
        d=q.gear.ROOT/ident
        f=rr.OUT/('W11-'+u+'.md')
        state='blocked'
        reason='Sounding Line · implementation and qualification'
        if (d/'COMPLETE.json').exists():
            if f.exists() and published.get(u)==filehash(f):
                state='landed'
                reason='[Verified report](r48/'+f.name+')'
            else:reason='Sounding Line · finished locally, publication check pending'
        elif (d/'FAILED.json').exists():reason='Sounding Line · inspect stopped attempt'
        elif (d/'RESERVATION.json').exists() and q.is_same_live_process(read(d/'RESERVATION.json')['native']):
            state='running'
            reason='Sounding Line · metered local CPU'
        elif ident in ready:
            state='runnable'
            reason='Sounding Line · qualified'
        elif u in ('AQ2-other','AQ3-next'):
            binding=q.gear.ROOT/actual(u[:3]+'-bind')
            if not (binding/'COMPLETE.json').exists():reason='Sounding Line · awaiting source counts'
            elif not read(binding/'execute_SUMMARY.json')['cells']['other_opens' if u=='AQ2-other' else 'bound']:
                reason='Sounding Line · closed at binding'
        rows.append(dict(unit=u,attempt=ident,state=state,evidence=reason,finished=(d/'COMPLETE.json').exists()))
        lines.append(f'| {u} | {state} | {reason} |')
    base=[x for x in rows if x['unit'].count('-')==1]
    progress=dict(eligible=len(base),completed=sum(x['finished'] for x in base),filed=sum(x['state']=='landed' for x in base))
    lines[2:2]=[f"Interrupt package · {progress['filed']}/{len(base)} verified ({100*progress['filed']/len(base):.1f}%). "
                f"{progress['completed']} finished locally. Exploratory follow-ups count separately.",'']
    specs=read(rr.SPECS)
    for v in rows:
        k='W11-'+v['unit']
        if k in specs:
            lines+=['','### ['+k+'](r48/'+k+'.md)','',*specs[k]['reader_block']]
    return lines+[''],dict(interrupt_units=rows,interrupt_progress=progress)


def binding2(b,rows):
    def count(name,c):
        rows.append(r.field(name,c['pairs'],c['people'],kind='support',obs=c['pairs']))
    c=b['complete']
    count('Pairs with all twelve answers',c)
    count('Adjacent pairs before filtering',b['adjacent'])
    for k,v in b['feelings'].items():count('Both '+label(k)+' ratings',v)
    for t in ('later_floor','earlier_floor'):count(label(t),b[t])
    for t in ('partner_before_filter','partner'):
        for kind,n in b[t].items():count(label(t)+' / '+kind,n)
    for k,v in b['levels'].items():
        prefix=label(k)+' / '
        rows.append(r.field(prefix+'floor',v['floor'],v['people'],obs=v['answers']))
        for j,(n,s) in enumerate(zip(v['counts'],v['shares']),1):
            rows.append(r.field(prefix+f'level {j} count',n,v['people'],obs=v['answers']))
            rows.append(r.field(prefix+f'level {j} share',s,v['people'],obs=v['answers']))
    question='How often can we compare two consecutive interactions reported on the same day?'
    prediction='The different-kind comparison requires at least 3,000 complete pairs with two distinct reported partner kinds.'
    sample=f"{c['pairs']:,} pairs from {c['people']:,} people had all six features on both reports."
    method=('Form consecutive pairs within each person and day before removing any missing ratings. Count levels over '
            'answered interaction reports once per item, including reports without a neighbor. Use the first answered partner kind.')
    body=(f"The later report had all four unpleasant features at their lowest level in {b['later_floor']['pairs']:,} pairs. "
          f"The earlier report did so in {b['earlier_floor']['pairs']:,}. "
          f"Partner kinds differed in {b['partner']['different']['pairs']:,} pairs. "
          +('The different-kind comparison opens.' if b['other_opens'] else 'The different-kind comparison stays closed.'))
    return question,prediction,sample,method,body,[sample,body]


def release(u):
    ident=actual(u)
    d,rec=r.proof(u,ident)
    t=read(d/'COMPLETE.json')
    rev=q.STATE/'reviews'/(ident+'.json')
    if not (t['unit']==ident and filehash(rev)==filehash(d/'LOCAL_REVIEW.json')==t['review_sha256']):
        raise ValueError('Wrong review')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    if not (usage['exit_code']==0 and usage['includes_all_descendants_and_exited_processes']
            and usage['cpu_seconds']==rec['cost_cpu_seconds']<=read(rev)['cap']):
        raise ValueError('Invalid meter')
    a=read(d/'execute_SUMMARY.json')
    if a['unit']!=ident:raise ValueError('Wrong unit')
    rec.update(aggregate=a,review_sha256=filehash(rev))
    rows=[]
    source=('OpenESM 0057, first wave.' if u.startswith('AQ2') else 'American Time Use Survey, Well-Being Module and Basic Activity and Who files, 2010, 2012, 2013 and 2021.')
    if u=='AQ2-bind':fields=binding2(a['cells'],rows)
    elif u=='AQ3-bind':fields=binding3(a['cells'],rows)
    elif u.startswith('AQ2-'):fields=diary(u,a,rows)
    else:fields=timeuse(u,a,rows)
    question,prediction,sample,method,basis,paragraph=fields
    block=paragraph+[a['limit']]
    if len(block)>12 or any('\n' in x for x in block):raise ValueError('Reader block too long')
    if not rows or len(set(v['quantity'] for v in rows))!=len(rows):raise ValueError('Missing or repeated labels')
    s=dict(question=question,prediction=prediction,sample=sample,source=source,method=method,
           basis=basis,limit=a['limit'],verdict=a['decision'],reader_block=block,
           withheld='Only aggregate evidence is released. Individual records stay private.',
           headline=rows[0]['quantity'],status='aggregate report')
    r.register(u,rows,rec,s)
