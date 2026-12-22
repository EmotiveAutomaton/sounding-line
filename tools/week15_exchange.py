"""Construct the Week 15 NS1.2 closing exchange solely from released aggregates.

The default invocation validates the two streams in memory. Actual filing is
gated on the entire roster in week15_return. No delivery or publication here.
"""
import csv
import hashlib
import io
import json
import math
from pathlib import Path

from runners.stage14.common import REPO, filehash, read

ROOT = REPO / 'docs/exchange'
OUT = ROOT / 'NS1/S/dec21a/02-close'
R48 = ROOT / 'r48'
SHEET = REPO / 'docs/design/stage-15/week15/SHEET_2026-12-21_B.md'
SHEET_HASH = 'a2cb1e9f82726e7c0b1e2cb02dd8eb08ca440cbb197fa4a2f64f421dac90a241'

# Reader, unit, availability, comparator. Select only the public table columns.
SOURCES = (
    ('G','PARETO-ceiling','At agreement','Assigned priorities and the feasible allocations'),
    ('G','PARETO-mediator','At the recorded public prefix','Even division and the actual agreement'),
    ('G','ARROW-lag-base','At successive diary prompts','Separate forward and reverse slopes'),
    ('G','ARROW-lag-cal','Constructed diaries with the original sampling layout','No planted moderation and alternative routes'),
    ('G','PREEMPT-cal','Fitted one-coordinate rival on the source schedule','Separate slopes below and above the personal mean'),
    ('G','CALLOUT-revert','At an owner response within 30 days','Exact return to the prior text'),
    ('G','COOL-edits','At a subsequent owner edit','Routine and prompted edits, pooled and matched by site, quarter and length'),
    ('G','COOL-bind','Support before fitting','150 exact prompted reverts by at least 80 owners'),
    ('T','CALLOUT-stack-bind','After the preceding revision','Same owner and post, with another or the same preceding editor'),
    ('T','CALLOUT-stack','At four matched edits in each regime','Later edits on other posts against site rates'),
    ('T','CALLOUT-menu-bind','Five words before opening','Complete pause and revision history'),
    ('T','CALLOUT-menu','At the menu in archive order','Marked versus streak menus under the two-second rule'),
    ('T','CALLOUT-reject-talk','After one additional record','Refusal versus the same position without refusal'),
    ('T','CALLOUT-horizon-bind','After an uncovered cell','Opportunities with and without stops'),
    ('T','CALLOUT-horizon','Before a subsequent paid choice','Surprise, hidden count and available improvement'),
    ('T','PARETO-accept','At the public proposal','Immediate acceptance at both scores of 18'),
    ('T','PARETO-reject','After a refused proposal','Next action and changes in proposed utility'),
)


def selected(u,k):
    if u=='PARETO-mediator':return k.endswith(' captured')
    if u=='ARROW-lag-cal':return ' LAG' in k or k.startswith('Observed ') or k=='Simulated panels'
    if u=='PREEMPT-cal':return k.endswith(' below over above') or k=='Residual carry'
    if u=='COOL-edits':return k.startswith('Pooled ')
    if u=='COOL-bind':return k in ('Exact prompted reverts','Reverting owners')
    if u=='CALLOUT-stack-bind':return k.startswith(('Eligible with','Owner'))
    return True


def require(ok,reason):
    if not ok:raise ValueError(reason)


def streams():
    require(filehash(SHEET)==SHEET_HASH,'Recheck the current sheet')
    messages={'G':[],'T':[]}
    hashes={}
    for peer,u,available,rival in SOURCES:
        tag='W15-'+u
        table=R48/(tag+'.csv')
        report=R48/(tag+'.md')
        record=REPO/'results/phase_2_4_stage_15/WEEK15'/(u+'.json')
        for path in (table,report,record):hashes[path.relative_to(REPO).as_posix()]=filehash(path)
        rec=read(record)
        x=rec['aggregate']
        require(rec['unit']==u and x['limit'] and x['sample'],'Invalid aggregate')
        approved={k:(v,m) for k,v,m in x['rows']}
        rows=list(csv.DictReader(io.StringIO(table.read_text(encoding='utf-8-sig'))))
        require(len(approved)==len(rows)==len({r['quantity'] for r in rows}),'R48 table changed')
        keys=set()
        for row in rows:
            k=row['quantity']
            if not selected(u,k):continue
            keys.add(k)
            expected,metric_unit=approved[k]
            value=float(row['estimate'])
            require(math.isfinite(value) and value==expected and metric_unit==row['unit'],'Estimate mismatch '+tag)
            interval=None
            if row['lower'] or row['upper']:
                interval=[float(row[key]) for key in ('lower','upper')]
                require(interval==list(x['intervals'][k]),'Interval mismatch '+tag)
            n=x.get('sizes',{}).get(k)
            require(n is None or n>=11,'Contributor floor')
            identity=tag+'-'+hashlib.sha256(k.encode()).hexdigest()[:16]
            messages[peer].append(dict(schema='NS1.2',id=identity,revision=1,supersedes=None,
                consumer=u.split('-')[0],scope=rec['scope'],status='description',population=x['sample'],
                cutoff=available,outcome=x['question'],metric=k,unit=metric_unit,direction='descriptive',
                estimate=expected,interval=interval,n=n,reason='Aggregate description from the released comparison',
                rival=rival,limit=x['limit'],action='No response required',report='../../../../r48/'+tag+'.md',
                target=k,horizon='Registered observation window',availability=available,
                gain_sign='See the named contrast. A forecast gain is the reference loss minus the fitted loss.',
                cost=dict(unit=u,charged=True,successful_cpu_seconds=rec['cost_cpu_seconds'],
                          accounting='Count each unit once across quantities. See the operating record for failed attempts.'),
                to=peer,**{'from':'S'}))
        require(keys,'Missing exchange measure '+tag)
        if u=='PARETO-mediator':require(len(keys)==5,'Missing mediator cutoff')
        if u=='PREEMPT-cal':require(len(keys)==5,'Missing fitted ratio or carry')
        if u=='ARROW-lag-cal':require(len([k for k in keys if ' LAG' in k])==9,'Missing lag size')
        if u=='COOL-edits':
            require(sum(k[-1:].isdigit() for k in keys)==24,'Missing pooled gap bands')
    ids=[r['id'] for stream in messages.values() for r in stream]
    require(len(ids)==len(set(ids)),'Repeated exchange id')
    json.dumps(messages,allow_nan=False)
    return messages,hashes


def ready(roster,done,closed,replays):
    roster,done,closed,replays=map(set,(roster,done,closed,replays))
    return (len(roster)==192 and len(replays)==128 and replays<=done and
            not done.intersection(closed) and done|closed==roster)


def closing_bytes(stamp,closed,head):
    messages,hashes=streams()
    require(hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()==
            'f4fae826b99b6e1c5b963b7efbcd27cfc4fe6392452ddb86cca853560188fdbe','Recheck release sources')
    index=[
        '# Week 15 closing exchange',
        '',
        'The ready list and reserve were empty at '+stamp+'. All 192 units have a disposition.',
        '',
        '[Full return](../../../../WEEK15_RETURN.md) · [Sources and file hashes](manifest.json) · [Opening exchange](../01-bind/INDEX.md)',
        '',
        'Use the closing streams as a standalone snapshot. They repeat some opening quantities. Count each source once. Neither reader owes a response.',
        '',
        '## For the simulation',
        '',
        '[Released quantities](to-G.jsonl) include the offline allocation ceiling and five captured shares. The pre-offer mediator failed the even-division screen. No recommendation was shown to the players.',
        '',
        'The lag controls found no qualifying detectable size. The one-coordinate rival gives ratios of fitted effects below and above the individual mean and a carry term. Its calibration did not justify the observed interference test.',
        '',
        'The response table gives exact restorations after another editor’s change. Self-reversal uses a later owner edit restoring the exact prior text. The six positive gap bands use edges of 30, 120, 720, 1,440 and 4,320 minutes. Re-acceptance shares are unavailable. '+closed['COOL-reaccept'],
        '',
        '## For the engine',
        '',
        '[Released quantities](to-T.jsonl) include the denominators, two-by-two forecasts, acceptance curve and refusal table. A prompted edit follows another editor on the same post within 30 days. A routine edit follows the owner. Each profile records a surface-only change, an increase in length, change above the site median and a supplied reason.',
        '',
        'A pause of at least two seconds or a revised word in the five preceding records marks a menu. Other complete prefixes count as streaks. Later revision flags limit real-time use. A refusal marks a bargaining record. The horizon comparison follows a revealed cell and conditions on buying again. None of these observations establishes what someone intended.',
    ]
    files={'INDEX.md':('\n'.join(index)+'\n').encode()}
    for peer,rows in messages.items():
        files['to-'+peer+'.jsonl']=''.join(json.dumps(row,sort_keys=True,ensure_ascii=False,
                                allow_nan=False)+'\n' for row in rows).encode()
    info={name:dict(bytes=len(data),lines=len(data.splitlines()),sha256=hashlib.sha256(data).hexdigest())
          for name,data in files.items()}
    manifest=dict(schema='NS1.2',sender='S',release_class='P aggregates',utc=stamp,split='Week 15 closure',
                  registration_commit=head,seed=0,source=hashes,sheet=SHEET_HASH,operators={Path(__file__).name:filehash(Path(__file__))},files=info)
    files['manifest.json']=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode()
    return files


def file_close(stamp,roster,recs,closed,replays,head):
    require(ready(roster,recs,closed,replays),'Incomplete Week 15 roster')
    files=closing_bytes(stamp,closed,head)
    OUT.mkdir(parents=True,exist_ok=True)
    require({p.name for p in OUT.iterdir()}<=files.keys(),'Unrecognized closing material')
    for name,data in files.items():
        path=OUT/name
        if not path.exists():
            with path.open('xb') as writer:writer.write(data)
        require(path.read_bytes()==data,'Existing closing exchange differs')


if __name__=='__main__':
    messages,hashes=streams()
    print('Preview only', {peer:len(rows) for peer,rows in messages.items()},len(hashes),'source hashes')
