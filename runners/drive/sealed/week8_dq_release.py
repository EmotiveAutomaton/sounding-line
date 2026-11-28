"""Apply R48 and the installed table-size limits to a whole DQ invocation.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null a
low-support family remains withheld. Under the alternative one eligible form
can carry the matched rotated correlations for the same contributors. The
failure direction is deriving a tiny complement or pooling unrelated controls.
Verdict bands, exhaustive: fine, coarse, summary or the existing withheld exit.
"""
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
from types import FunctionType

import numpy as np
from independent_release import Entry, decide
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure
from runners.drive.sealed import week7_tmp1_shell as shell

ROTATIONS=tuple(f'rotated_{i:03d}' for i in range(200))
FORMS=('fine','coarse','summary')


def correlation(name,labels):
    return (name in ('traits.csv','channels.csv','conversation_affect.csv','conversation_traits.csv')
            or (name=='stability.csv' and labels[-1]!='mean'))


def inject(function,**bindings):
    # Give the pinned producer its usual call interface, plus a receiver observer.
    fn=FunctionType(function.__code__,{**function.__globals__,**bindings},function.__name__,
                    function.__defaults__,function.__closure__)
    fn.__kwdefaults__=function.__kwdefaults__
    return fn


def observe(panels,producer,callback):
    """Capture the 200 indexed rotated estimates inside the seal before summarisation."""
    class Captured(panels.Results):
        def write(self,dest):
            self_result=super().write(dest)
            callback(self)
            return self_result
    return inject(producer,evaluate=inject(panels.evaluate,Results=Captured))


def spec(base):
    extra=['form','first_part','last_part']
    result={}
    for name,(header,intervals,categories) in base.items():
        result[name]=[list(header)+extra,intervals,{**categories,'form':list(FORMS)}]
        if name in ('traits.csv','channels.csv','conversation_affect.csv','conversation_traits.csv','stability.csv'):
            prefix=name.removesuffix('.csv')
            labels=header[:header.index('n')]
            result[prefix+'_rotations.csv']=[
                [*labels,'n','lo','hi',*extra,*ROTATIONS],[['lo','hi']],
                {**{k:categories[k] for k in labels},'form':list(FORMS)}]
    for file,indices in [('summary_stat.csv',()),('summary_corr.csv',ROTATIONS)]:
        result[file]=[['n','estimate','lo','hi','rotLo','rotMedian','rotHi',*extra,*indices],
                      [['lo','hi'],['rotLo','rotHi']],{'form':['summary']}]
    return result


def select(producer_dir,base,observed,universe,known,parts,additional=()):
    contract=spec(base)
    rows=[]
    for path in sorted(producer_dir.iterdir()):
        name=path.name
        if name not in base or path.is_symlink():raise SealedFailure(14,'Unexpected producer output')
        with path.open(encoding='utf8',newline='') as stream:
            reader=csv.DictReader(stream,strict=True)
            header=base[name][0]
            if reader.fieldnames!=header:raise SealedFailure(14,'Unbound producer header')
            for r in reader:
                labels=tuple(r[k] for k in header[:header.index('n')])
                raw=observed.trained.get((name,labels))
                if raw is None:raise SealedFailure(14,'Missing direct contributors')
                people=frozenset(raw[0])
                if int(r['n'])!=len(people) or not people<=universe:
                    raise SealedFailure(14,'Source membership does not match')
                ctrl=observed.controls[(name,labels)][1]
                rotation=None
                if correlation(name,labels) and len(ctrl)==200 and np.isfinite(ctrl).all():
                    rotation={**{k:r[k] for k in header[:header.index('n')]},'n':r['n'],'lo':r['lo'],'hi':r['hi'],
                              **{k:format(float(v),'.7g') for k,v in zip(ROTATIONS,ctrl,strict=True)}}
                rows.append((name,labels,people,r,rotation))
    for name,labels,people,r in additional:
        if name not in base or type(people)!=frozenset or int(r['n'])!=len(people) or not people<=universe:
            raise SealedFailure(14,'Unbound supplemental cell')
        rows.append((name,labels,people,r,None))
    for form in FORMS:
        chosen=rows
        if form=='coarse':
            chosen=[x for x in rows if x[0] in ('traits.csv','channels.csv','contrast.csv','conversation_affect.csv','reliability.csv')]
        if form=='summary':
            chosen=[x for x in rows if (x[0],x[1]) in (
                ('contrast.csv',('diagonalMinusOther',)),('conversation_affect.csv',('worry','affect')))]
            if len(chosen)!=1:continue
        if not chosen:continue
        # The rotated row and its point estimate have exactly the same roster.
        entries={}
        checks={}
        for name,labels,people,r,rotation in chosen:
            value=dict(form=form,first_part=parts[0],last_part=parts[-1])
            if form=='summary':
                file='summary_corr.csv' if rotation else 'summary_stat.csv'
                summary=dict(estimate=r['value'],**{k:r[k] for k in ('n','lo','hi','rotLo','rotMedian','rotHi')},**value)
                if rotation:summary.update({k:rotation[k] for k in ROTATIONS})
                entries[file]=[summary]
                checks[file]=[Entry(dict(n=len(people)),people)]
                continue
            entries.setdefault(name,[]).append({**r,**value})
            checks.setdefault(name,[]).append(Entry(dict(n=len(people)),people))
            if rotation is not None:
                file=name.removesuffix('.csv')+'_rotations.csv'
                entries.setdefault(file,[]).append({**rotation,**value})
        approved,_=decide([(i,name,rs) for i,(name,rs) in enumerate(checks.items(),1)],universe,known)
        if any(len(approved.get(name,[]))!=len(v) for name,v in checks.items()):continue
        # Size is checked before selecting a form, including the matched null.
        encoded={}
        for name,rs in entries.items():
            if len(rs)>2000:break
            buf=io.StringIO(newline='')
            writer=csv.DictWriter(buf,fieldnames=contract[name][0],lineterminator='\n')
            writer.writeheader();writer.writerows(rs)
            encoded[name]=buf.getvalue().encode('utf8')
        if len(encoded)!=len(entries) or sum(map(len,encoded.values()))>262144:continue
        with TemporaryDirectory() as tmp:
            for name,v in encoded.items():(Path(tmp)/name).write_bytes(v)
            shell.check_tables(Path(tmp),contract)
        return encoded
    raise SealedFailure(12,'No disclosable complete form fits the installed gate')
