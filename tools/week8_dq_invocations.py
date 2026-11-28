"""Read only gated DQ tables and reconcile the requested and completed part lists."""
import csv
import math
from datetime import datetime,timezone
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.sealed.week8_dq import fisher_pool,next_parts,validate_parts
from runners.stage14.common import read,filehash
from tools import week8_prepare_dq as builds


def inspect(unit,requested):
    validate_parts(requested)
    directory=builds.tp.gear.ROOT/unit
    review=builds.STATE/'reviews'/(unit+'.json')
    q=read(review)
    if q['unit']!=unit or q['invocation_kind']!='research':raise ValueError('Not a registered reader study')
    submitted=read(directory/'SUBMITTED.json')
    if submitted['entry']!=q['r48']['entry_sha256'] or submitted['source']!=q['source']:raise ValueError('Sealed submit receipt differs')
    exit=read(directory/'EXIT.json')
    elapsed=exit['elapsed_seconds']
    if elapsed<=0:raise ValueError('Invalid native elapsed time')
    base=dict(unit=unit,card=q['card'],named=list(requested),elapsed_seconds=elapsed,requested_cpu=q['cap'],wrapper_exit=exit['code'])
    if (directory/'FAILED.json').exists():
        proof=read(builds.SHARED/(unit+'.native.json'))
        if 'job='+submitted['entry'][:16]+' ' not in proof['receipt']:raise ValueError('Native job hash differs')
        return dict(**base,native_exit=proof['native'],gate=proof['gate'],completed=[],tables={},
                    stopped_before_two_thread_cpu_cap=2*elapsed<q['cap'])
    if exit['code']!=0:raise ValueError('Inconsistent successful exit')
    _,result,_=builds.terminal(unit)
    identity=set()
    for name in result['aggregates']:
        with (directory/'gated-return'/name).open(encoding='utf8',newline='') as f:
            for r in csv.DictReader(f):
                if int(r['n'])<11 or r['form'] not in ('fine','coarse','summary'):
                    raise ValueError('Malformed gated DQ row')
                identity.add((r['form'],int(r['first_part']),int(r['last_part'])))
    if len(identity)!=1:raise ValueError('Ambiguous form or completed parts')
    form,start,end=next(iter(identity))
    completed=list(range(start,end+1))
    if not completed or completed!=list(requested)[:len(completed)]:raise ValueError('Only a completed prefix may be released')
    return dict(**base,native_exit=0,gate='passed',form=form,completed=completed,tables=result['aggregates'])


def proposed(history,drain,now=None):
    now=now or datetime.now(timezone.utc)
    if not history or history[0]['named']!=[0] or len(history)>=3:return []
    completed=[]
    for inv in history:
        if inv['native_exit'] or not inv['completed']:return []
        completed.extend(inv['completed'])
    return next_parts(completed,history[0]['elapsed_seconds'],max(0,(drain-now).total_seconds()))


def correlations(invocations):
    """Join every released point to its 200 matching same-index rotated heads."""
    if len({r['card'] for r in invocations})>1:raise ValueError('Written and spoken sources must be pooled separately')
    claimed=set()
    for inv in invocations:
        parts=inv['completed']
        if parts and claimed.intersection(validate_parts(parts)):raise ValueError('A completed part appears in two invocations')
        claimed.update(parts)
    groups={}
    separate=[]
    for inv in invocations:
        if inv.get('gate')!='passed':continue
        directory=builds.tp.gear.ROOT/inv['unit']/'gated-return'
        for name,digest in inv['tables'].items():
            if name.endswith('_rotations.csv'):continue
            if filehash(directory/name)!=digest:raise ValueError('Gated file no longer binds')
            with (directory/name).open(encoding='utf8',newline='') as f:
                reader=csv.DictReader(f)
                labels=reader.fieldnames[:reader.fieldnames.index('n')]
                rows=list(reader)
            rotations={}
            partner=name.removesuffix('.csv')+'_rotations.csv'
            if partner in inv['tables']:
                if filehash(directory/partner)!=inv['tables'][partner]:raise ValueError('Rotation file changed')
                with (directory/partner).open(encoding='utf8',newline='') as f:
                    for r in csv.DictReader(f):
                        k=tuple(r[x] for x in labels)
                        if k in rotations:raise ValueError('Repeated gated rotation row')
                        rotations[k]=r
            for r in rows:
                key=tuple(r[x] for x in labels)
                ctrl=r if name=='summary_corr.csv' else rotations.pop(key,None)
                values=(r.get('value') or r.get('estimate'))
                if ctrl is None:
                    separate.append(dict(unit=inv['unit'],table=name,labels=key,entry=r))
                    continue
                if any(ctrl[x]!=r[x] for x in ('n','first_part','last_part','form')):raise ValueError('Rotated statistic uses a different group')
                group=(name,key,r['form'])
                groups.setdefault(group,[]).append((inv['completed'],int(r['n']),float(values),
                                                     [float(ctrl[f'rotated_{i:03}']) for i in range(200)]))
            if rotations:raise ValueError('Unmatched rotation cells')
    out=[]
    for (name,key,form),rows in groups.items():
        def at(index):
            readings=[(p,form,(name,key),index,n,point if index<0 else control[index]) for p,n,point,control in rows]
            if any(not math.isfinite(v) or abs(v)>1 for *_,v in readings):raise ValueError('Invalid released correlation')
            if any(abs(v)==1 for *_,v in readings):return None
            return fisher_pool(readings)
        out.append(dict(table=name,labels=key,form=form,parts=[p for part,n,x,cs in rows for p in part],
                        people=sum(n for _,n,_,_ in rows),value=at(-1),rotations=[at(i) for i in range(200)],
                        individual=[dict(parts=list(p),n=n,value=x) for p,n,x,_ in rows]))
    return out,separate


def trait_ceilings(invocation):
    """Attach a descriptive upper bound only when that invocation released both inputs."""
    if invocation['card']!='TMP5' or invocation.get('gate')!='passed':return []
    folder=builds.tp.gear.ROOT/invocation['unit']/'gated-return'
    def rows(name):
        digest=invocation['tables'].get(name)
        if not digest:return []
        if filehash(folder/name)!=digest:raise ValueError('Released table changed')
        with (folder/name).open(encoding='utf8',newline='') as stream:return list(csv.DictReader(stream))
    reliability={r['output']:r for r in rows('reliability.csv')}
    reported=[]
    for row in rows('traits.csv'):
        other=reliability.get(row['reading'])
        ceiling=None
        if other and all(other[k]==row[k] for k in ('first_part','last_part','form')):
            value=float(other['value'])
            if math.isfinite(value) and 0<value<=1:ceiling=math.sqrt(.80*value)
        reported.append(dict(reading=row['reading'],trait=row['trait'],n=int(row['n']),assumed_trait_reliability=.80,
                             split_half_n=int(other['n']) if other else None,ceiling=ceiling,
                             upper_over_ceiling=float(row['hi'])/ceiling if ceiling else None))
    return reported
