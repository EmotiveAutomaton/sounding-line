"""July A1 structural input. No joining, aggregation of scores, or linking of players.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
import sys
import time
from pathlib import Path
from runners.drive.cards import week18_queue as w
from runners.drive.cards import week18_clock_queue as lease

MOD='runners.drive.cards.week18_a1'
D=w.STORE/'A1'
OUT=D/'attempt01'
SLUG='lichess-2026-07'
ROOT='open/'+SLUG+'/'
TABLE=ROOT+'raw/games_clock_termination_summary.parquet'
CHECKSUM='4196446d2d68902e825eb45365ba31db11c9fa86d1da81d0891355e6dc1475cf'
PINS={'SOURCE.json':'241a6b3cd68e6c383c0d72be037592eb6a455832d19525ac69aae7e4b48c78d0',
      'MANIFEST.json':'75db1d9dfb5e52324f17f0a7050e170f933c21fd81fd4c67ea3cf3ba6ce9226c',
      'CLOCK_CHECKS.json':'14944091e45eb8d14f51d895b2bf7eae3e36cf20842bac8b8c281fb7e5f8a340',
      'READY.json':'dca346504afecf5c2e0faf859bd86d21a3be6f47de739b201c0f28b8afd1b455',
      'REPORTING_R48.md':'cefcf877e4ced3762e73c6b940d255a8703a17184d73a99929cf1bfb50920227',
      'SCHEMA.json':'0c36fac9524a26a2410f879199669225abf875ae6a7716850ec3465dd20ff0de'}


def batches(pf,rows,folder=None):
    import numpy as np
    first=0
    for block in pf.iter_batches(columns=['game_idx'],batch_size=262144,use_threads=False):
        arr=block.column(0)
        w.require(not arr.null_count,'Missing sequence')
        w.require(np.array_equal(arr.to_numpy(),np.arange(first,first+len(arr))),'Source order')
        first+=len(arr)
        if folder:
            w.atomic(folder/'SCAN.json',dict(at=w.now(),rows=first))
    w.require(first==rows==pf.metadata.num_rows,'Incomplete release')
    return first


def fixture():
    import pyarrow as pa
    import pyarrow.parquet as pq
    pa.set_cpu_count(1)
    pa.set_io_thread_count(1)
    def test(ix):
        h=pa.BufferOutputStream()
        pq.write_table(pa.table({'game_idx':ix}),h,row_group_size=2)
        return batches(pq.ParquetFile(pa.BufferReader(h.getvalue())),4)
    w.require(test([0,1,2,3])==4,'Fixture size')
    for x in ([0,2,1,3],[0,1,1,3],[0,1,None,3]):
        try:
            test(x)
        except RuntimeError:
            continue
        raise RuntimeError('Accepted corrupt order')
    return pa.__version__


def inputs():
    base=w.b.root()
    get=lambda rel:w.b.under(base,rel)
    top=w.read(get(w.b.REQUEST))
    w.require(top['commission']=='DC-20261226-R48','Commission')
    entry,=[x for x in top['entries'] if x['slug']==SLUG]
    w.require(entry['slot']=='A1' and entry['state']=='promoted' and entry['ready'] is True
              and entry['transfer_class']=='P','Promotion required')
    for key in ('manifest','clocks','source','receipt','schema'):
        obj=entry[key]
        w.require(obj['path']==ROOT+Path(obj['path']).name and
                  obj['sha256']==PINS[Path(obj['path']).name],'Handoff metadata')
        w.b.checked(base,obj['path'],obj)
    for name,checksum in PINS.items():
        w.require(w.b.sha(get(ROOT+name))==checksum,'Metadata drift')
    s=w.read(get(ROOT+'SOURCE.json'))
    table,=[x for x in s['local_files'] if x['role']=='table']
    spec=w.read(get(ROOT+'SCHEMA.json'))['schema']
    w.require(table['path']==TABLE and table['sha256']==CHECKSUM
              and table['bytes']==get(TABLE).stat().st_size==4290786863,'Projection')
    w.require(spec['rows']==89288421,'Size')
    return get(TABLE),spec


def review():
    w.check_stop()
    w.require(w.pins()==w.read(w.STORE/'REVIEW.json')['pins'],'Binder drift')
    inputs()
    return dict(code=w.filehash(Path(__file__)),parent=w.filehash(Path(lease.__file__)),
                registration=w.filehash(w.b.D/'ROOMS-2_JULY.md'),metadata=PINS,data=CHECKSUM,
                binder=w.filehash(w.STORE/'REVIEW.json'),fixture=fixture(),release=False)


def check(pin):
    w.require(w.filehash(D/'REVIEW.json')==pin and w.read(D/'REVIEW.json')==review(),'Pin drift')


def child(pin):
    from pyarrow import parquet
    rec=w.read(OUT/'START.json')
    w.require(rec['review']==pin and w.is_same_live_process(rec['native']) and
              any(p.name==rec['slot'] and w.read(p)['native']==rec['native'] and
                  w.read(p)['attempt_root']==str(OUT) for p in w.q.R.lease_paths()),'Lease')
    w.q.apply_profile()
    lease.verify_parent()
    check(pin)
    w.freeze(OUT/'PROFILE.json',dict(native=w.native_identity(),at=w.now(),gpu=False,threads=1))
    p,schema=inputs()
    w.require(w.b.sha(p)==CHECKSUM,'Full digest')
    with parquet.ParquetFile(p) as pf:
        w.require(set(pf.schema_arrow.names)==set(schema['columns']),'Fields')
        n=batches(pf,schema['rows'],OUT)
    w.require(w.b.sha(p)==CHECKSUM,'Projection changed')
    check(pin)
    w.freeze(OUT/'STRUCTURE.json',dict(edition=SLUG,rows=n,sequence=True,release=False,
             pool=False,prior_ply_eval=False,human_fold=False))


def serve(key):
    check(key)
    native=w.native_identity()
    w.freeze(D/'LAUNCH.json',dict(native=native,at=w.now(),review=key))
    claim=None
    try:
        while not claim:
            w.check_stop()
            if lease.PREVIOUS.exists():
                lease.verify_parent()
                if w.prior()==0:
                    check(key)
                    claim=w.claim(OUT,'ROOMS-2-A1',key)
                phase='waiting for unreserved slot'
            else:
                w.require(w.is_same_live_process(w.read(w.STORE/'LAUNCH.json')['native']),'Binder absent')
                phase='waiting for structural batch'
            if not claim:
                w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase=phase))
                time.sleep(30)
        with w.q.K.measured_child(OUT,'execute',[sys.executable,'-B','-m',MOD,'child',key]) as p:
            while p.poll() is None:
                w.check_stop()
                snap=w.q.old.resource_snapshot()
                w.require(snap['disk_free_GiB']>=20 and snap['ram_available_GiB']>=4 and
                          snap['commit_headroom_GiB']>=6,'Hardware floor')
                w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase='scan',cpu=w.q.K.job_cpu(p)))
                time.sleep(2)
            w.require(p.poll()==0,'A1 scan exit')
        w.freeze(D/'EXIT.json',dict(at=w.now(),structure=w.filehash(OUT/'STRUCTURE.json'),
                 usage=w.filehash(OUT/'EXECUTE_JOB_USAGE.json'),release=False))
        w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase='structural audit'))
    except Exception as e:
        w.freeze(D/'FAILED.json',dict(at=w.now(),reason=type(e).__name__))
        raise
    finally:
        if claim:
            w.q.old.release_slot(*claim)


if __name__=='__main__':
    if sys.argv[1:]==['review']:
        r=review()
        D.mkdir(exist_ok=True)
        w.freeze(D/'REVIEW.json',r)
        print(w.filehash(D/'REVIEW.json'))
    elif len(sys.argv)==3 and sys.argv[1]=='serve':
        serve(sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1]=='child':
        child(sys.argv[2])
    else:
        raise SystemExit(2)
