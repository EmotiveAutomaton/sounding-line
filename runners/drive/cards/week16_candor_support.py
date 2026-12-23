"""Workstation-only CANDOR pairing and source checks. No media or response values.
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
ATTENTION='_handoffs/repo-requests/DC-20261126-CANDOR-ATTENTION'
OLD_RETURN='6541e366737d547912731b14eec3c33d0e9173bf2c221118e3785ca665d454ad'
FEATURES=('processed/features/audio_video_features.parquet',
          'processed/features/audio_video_features.csv')


def dependencies(root,inventory,prior,pins):
    """A changed source triggers review. A size check never grants read access."""
    root=root.resolve(strict=True)
    base=(root/KEY).resolve(strict=True)
    folder=(root/ATTENTION).resolve(strict=True)
    require(base.is_relative_to(root) and folder.is_relative_to(root),'Source path outside archive')
    records={Path(r['path']).as_posix():r for r in inventory['local_files']}
    require(len(records)==len(inventory['local_files']),'Duplicate catalogue member')
    budget=gate.ReadBudget(root)
    for k in ('clock','speech','survey'):
        rel,size,h=pins[k]
        path='processed/'+rel
        r=records[KEY+'/'+path]
        p=budget.reserve(base/path)
        require(p.stat().st_size==r['bytes']==size and filehash(p)==r['sha256']==h,
                'Changed timing or survey source')
    for rel,h in prior.items():
        if rel==KEY+'/'+TABLE:
            require(h==pins['survey'][2],'Survey pin mismatch')
        else:
            require(filehash(budget.reserve(root/rel))==h,'Review changed provider documentation')
    receipt=budget.reserve(folder/'RETURN.md')
    receipt_hash=filehash(receipt)
    same=(receipt_hash==OLD_RETURN and set(folder.iterdir())=={receipt})
    sizes=[]
    for rel in FEATURES:
        p=base/rel
        require(not p.is_symlink() and p.resolve(strict=True).is_relative_to(base) and p.is_file()
                and p.stat().st_size==records[KEY+'/'+rel]['bytes'],'Changed acoustic inventory')
        sizes.append(p.stat().st_size)
    return dict(attention_key_pending=same,oversize_all=min(sizes)>budget.maximum,
                declared_bytes=sizes,reader_limit=budget.maximum,verified_trio=True,
                acoustic_reads=0,attention_hash=receipt_hash)


def check_dependencies():
    import os
    from runners.drive.sealed.week6_sc2_source_v1 import PINS
    from runners.stage14.common import REPO,now,atomic
    support.pinned([KEY],[])
    inventory=read(support.locate(KEY)/'SOURCE.json')
    require(inventory['release_pins']['tabular']=='aceb2415a7232feee316c483893e61fd194bd111',
            'Check tabular edition')
    prior=read(REPO/'results/phase_2_4_stage_15/WEEK7/CAD1_ATTENTION_KEY_REVIEW_20261126.json')
    item=dependencies(Path(os.environ['SOUNDING_LINE_DATA_ROOT']),inventory,prior['document_hashes'],PINS)
    item.update(at=now(),source_check=filehash(Path(__file__)))
    atomic(support.w.STATE/'inspections'/'candor-input-status.json',item)
    return item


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


if __name__=='__main__':
    status=check_dependencies()
    print({k:status[k] for k in ('attention_key_pending','oversize_all','verified_trio','acoustic_reads')})
