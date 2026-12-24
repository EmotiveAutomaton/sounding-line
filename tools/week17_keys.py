"""Independent, structural day and visit reconstruction for Week 17."""
import time
import pandas as pd
from runners.stage14.common import now,freeze,read,filehash
from runners.drive.cards import week17 as w,week17_bind as b
from runners.drive.cards.week15 import require
from pathlib import Path


def adjacency(x):
    require(not x.duplicated(['id','day']).any(),'Duplicate day key')
    x=x.sort_values(['id','day'])
    clocks=pd.to_datetime(x.date,utc=True,errors='raise')
    hit=x.id.eq(x.id.shift()) & x.day.diff().eq(1)
    require((clocks.diff()[hit]>pd.Timedelta(0)).all(),'Day order conflicts with clocks')
    serial=set(zip(x.id,x.day))
    require(sum((who,day-1) in serial for who,day in serial)==int(hit.sum()),'Bad within-person adjacency')
    return dict(people=int(x.id.nunique()),days=len(x),pairs=int(hit.sum()),
        pair_people=int(x.loc[hit,'id'].nunique()),gaps=int(x.id.eq(x.id.shift()).sum()-hit.sum()))


def check():
    test=pd.DataFrame(dict(id=[1,2,1,1],day=[1,2,2,4],
        date=['2026-01-01T02:00Z','2026-01-03T00:00Z','2026-01-02T04:00Z','2026-01-04T04:00Z']))
    require(adjacency(test)['pairs']==1,'Day fixture')
    file=b.one('openesm-0075','*_ts.tsv')
    data=adjacency(pd.read_table(file,usecols=['id','day','date']))
    require(data['gaps']==read(b.folder('openesm-0075')/'CLOCK_CHECKS.json')['day_gaps'],'Diary gap check')
    binds={k:filehash(w.completed(k+'-bind')/'COMPLETE.json') for k in ('SOCIAL','NONFUNG','DERIVE','WASH')}
    pins=[Path(__file__),file,b.folder('openesm-0075')/'CLOCK_CHECKS.json']
    visits={}
    for s in b.F['WASH'].split()[2:5]:
        ids=b.one(s,'participants.tsv')
        events=b.one(s,'events.tsv')
        pins.extend([ids,events])
        x=pd.read_table(ids,usecols=lambda k:k=='participant_id' or k.lower().endswith('_drug')).dropna()
        cols=[k for k in x.columns if k!='participant_id']
        require(x.participant_id.is_unique and len(cols)>=2,'Missing participant schedule')
        y=pd.read_table(events,usecols=['participant_id','session','file_index','onset','source_row'])
        n=y.groupby('participant_id').session.nunique()
        require(set(x.participant_id)==set(n[n==len(cols)].index),'Schedule versus observed visits')
        y=y.loc[y.participant_id.isin(x.participant_id)].sort_values(['file_index','source_row'])
        require(y.onset.notna().all() and y.groupby('file_index').onset.diff().dropna().gt(0).all(),'Trigger order')
        visits[s]=dict(people=len(x),visits=len(cols),markers=len(y))
    result=dict(adjacency=data,complete=visits,binds=binds,pins={str(p):filehash(p) for p in pins})
    freeze(w.STATE/'verified-clock-keys.json',result)
    print(data,visits)


if __name__=='__main__':
    try:
        check()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),cpu_seconds=time.process_time(),
               kind='day and visit key verification'))
