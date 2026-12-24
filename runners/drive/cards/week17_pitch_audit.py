"""Independent pitch join by per-recording start and end indexes.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: shared audio can create a false positive
under the null. Under the alternative, mixing two voices can falsely depress
recovery. Rebuild interval ownership independently and verify all exclusions.
Verdict bands per arm, exhaustive: stop on bad keys, withhold sparse or
ambiguous frames, retain agreement for further qualification only.
"""
from bisect import bisect_left,bisect_right
import numpy as np
from .week15 import require


def reconstruct(spans,frames,contexts):
    spans=list(spans)
    by_key={}
    groups={}
    folds={}
    for t in spans:
        key=t.session,t.sequence
        require(all(isinstance(x,(int,np.integer)) for x in (t.sequence,t.start,t.stop)) and
                t.session and t.person and t.start>=0 and t.stop>t.start and key not in by_key,'Bad key')
        by_key[key]=t
        groups.setdefault(t.session,[]).append(t)
        folds.setdefault(t.person,set()).add(t.fold)
    require(set(by_key)==set(contexts) and set(contexts.values())<={None,0,1} and
            all(len(x)==1 for x in folds.values()),'Context or split mismatch')
    channels={}
    members={(t.session,t.person) for t in spans}
    for f in frames:
        ch=f.session,f.person
        rows=channels.setdefault(ch,[])
        require(all(isinstance(x,(int,np.integer)) for x in (f.start,f.stop)) and
                ch in members and 0<=f.start<f.stop and (not rows or rows[-1].start<f.start),'Invalid clock')
        rows.append(f)
    starts={ch:[f.start for f in v] for ch,v in channels.items()}
    out=[]
    for room,turns in groups.items():
        require(len({s.fold for s in turns})==1,'Split room')
        left=[t.start for t in turns]
        right=sorted(t.stop for t in turns)
        require(left==sorted(left),'Nonmonotone clocks')
        for j,t in enumerate(turns):
            ch=room,t.person
            times=starts.get(ch,[])
            values=[]
            for f in channels.get(ch,[])[bisect_left(times,t.start):bisect_left(times,t.stop)]:
                if f.stop>t.stop or f.hz is None or not np.isfinite(f.hz) or f.hz<=0:
                    continue
                count=bisect_left(left,f.stop)-bisect_right(right,f.start)
                if count==1:
                    values.append(f.hz)
            center=spread=partner=None
            if len(values)>=10:
                semitones=12*np.log2(values)
                center=float(semitones.mean())
                spread=float(semitones.std(ddof=1))
            if j:
                prev=turns[j-1]
                require(prev.sequence+1==t.sequence,'Missing turn')
                if prev.person!=t.person and t.start>=prev.stop:
                    partner=out[-1][6]
            out.append((room,t.sequence,t.person,t.fold,contexts[room,t.sequence],len(values),
                        center,spread,partner))
    return out


def slopes(context,spread,partner,center,controls,who,room):
    """Reconstruct the two within-person slopes separately."""
    from .week17_pause_replay import residual
    keys=np.unique(room)
    return (residual(-context,spread,np.c_[controls,partner],who,room,keys),
            residual(partner,center,np.c_[controls,context],who,room,keys))
