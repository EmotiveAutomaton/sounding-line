"""Start the reviewed queue reader after its exact predecessor releases the lane. No signal is sent to a process."""
from pathlib import Path
import argparse,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runners.stage14.common import read,filehash,atomic,now
from runners.stage9.process_identity import is_same_live_process,native_identity
from tools import week11_queue as q
def handoff(lane,folder):
    p=folder/(lane+'-handover.json');spec=read(p)
    if lane not in ('local','Spark') or spec['lane']!=lane or spec['reader_sha256']!=filehash(Path(q.__file__)):
        raise ValueError('Handover scope differs')
    atomic(folder/(lane+'-waiting.json'),dict(at=now(),native=native_identity()))
    stop=time.monotonic()+120
    while is_same_live_process(spec['previous']):
        if time.monotonic()>=stop:raise TimeoutError('Previous reader still owns its lane. No process was signalled.')
        time.sleep(.35)
    active=read(q.STATE/'active.json')
    if active['block']!=spec['block'] or filehash(q.STATE/('block-'+str(spec['block']))/'plan.json')!=active['sha256']:
        raise ValueError('Active plan is not the reviewed successor')
    with (folder/(lane+'-reader.log')).open('ab') as f:
        a=subprocess.Popen([str(ROOT/'.venv/Scripts/python.exe'),'-B','tools/week11_queue.py',lane],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    atomic(folder/(lane+'-started.json'),dict(at=now(),launcher=native_identity(a.pid),plan=active['sha256']))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('lane',choices=['local','Spark']);a.add_argument('folder',type=Path);args=a.parse_args()
    folder=args.folder.resolve()
    if folder.parent!=q.STATE.resolve() or not folder.name.startswith('reader-transition-'):raise ValueError('Unexpected private record directory')
    handoff(args.lane,folder)
