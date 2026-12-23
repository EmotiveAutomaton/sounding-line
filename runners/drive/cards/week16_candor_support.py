"""Workstation-only CANDOR pairing checks. No media, response or content columns.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null splitting a pair can
produce a false positive in the direction of a familiar speaker. Under
the alternative mismatched partners can hide a change. Require reciprocal
links before filtering, and keep the entire graph intact in either case.
Verdict bands per arm, exhaustive: reject changed keys or documents.
An absent fold holds paired prediction. A small fold bars its release.
This check issues no estimate and cannot qualify a failed detector.
"""
from hashlib import sha256
from pathlib import Path
import pyarrow.parquet as pq
from runners.stage14.common import read,filehash
from . import week6_sealed_support_v1 as gate, week16_support as support
from .week15 import require

KEY='private/candor'
TABLE='processed/surveys/survey.parquet'
COLUMNS=['conversation_id','user_id','partner_id']


def source():
    support.pinned([KEY],[])
    base=support.locate(KEY)
    inventory=read(base/'SOURCE.json')
    require(inventory['release_pins']['tabular']=='aceb2415a7232feee316c483893e61fd194bd111',
            'Check tabular edition')
    records=[v for v in inventory['local_files'] if Path(v['path']).as_posix()==KEY+'/'+TABLE]
    path=gate.ReadBudget(base).reserve(base/TABLE,passes=2)
    require(len(records)==1 and path.stat().st_size==records[0]['bytes']
            and filehash(path)==records[0]['sha256'],'Different survey edition')
    return path


def split(rows):
    """Connect every participant before filtering by availability of a measure."""
    require(list(rows.columns)==COLUMNS and rows.notna().all().all()
            and not rows.duplicated(COLUMNS[:2]).any(),'Invalid survey key')
    require(all(isinstance(x,str) and x.strip() for col in COLUMNS for x in rows[col]),
            'Invalid survey key')
    parent={}
    def find(k):
        parent.setdefault(k,k)
        while parent[k]!=k:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k
    for _,pair in rows.groupby('conversation_id',sort=False):
        require(len(pair)==2,'Incomplete call')
        (_,a,x),(_,b,y)=pair.itertuples(index=False,name=None)
        require(a!=b and x==b and y==a,'Swapped rating owner')
        left,right=find(a),find(b)
        parent[max(left,right)]=min(left,right)
    group=rows.user_id.map(find)
    fold=group.map(lambda k:int(sha256(('W16|CANDOR|'+k).encode()).hexdigest(),16)%5)
    return group,fold


def screen(frame):
    group,fold=split(frame)
    repeat=frame.user_id.duplicated(keep=False)
    ids=frame.user_id
    return dict(repeated_people=gate.unique_people(ids[repeat])>=gate.MIN_N,
        repeated_components=group[repeat].nunique()>=gate.MIN_N,
        occupied=bool(set(fold[repeat])==set(range(5))),
        train_supported=all(gate.unique_people(ids[repeat&fold.ne(i)])>=gate.MIN_N for i in range(5)),
        folds_releasable=all(gate.unique_people(ids[repeat&fold.eq(i)])>=gate.MIN_N for i in range(5)))


def inspect():
    with pq.ParquetFile(source()) as table:
        require(all(table.schema_arrow.names.count(k)==1 for k in COLUMNS),'Unexpected survey layout')
        keys=table.read(columns=COLUMNS,use_threads=False).to_pandas(use_threads=False)
    require(len(keys)==3312 and keys.conversation_id.nunique()==1656,'Call count changed')
    return screen(keys)
