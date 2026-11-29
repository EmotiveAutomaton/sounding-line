"""Block-level behavior when independent hosts finish, or one prerequisite fails."""
import json
from datetime import datetime,timedelta,timezone
from pathlib import Path
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week9_queue as queue, week9_sealed as sealed


def entry(unit,lane='local',needs=(),filler=False):
    return dict(unit=unit,card='TRT1' if lane=='Spark' else 'SET1',needs=needs,lane=lane,filler=filler)


def block(*items):
    return dict(block=1,units=items,deadline=(datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat())


@pytest.fixture
def paths(tmp_path,monkeypatch):
    state=tmp_path/'state'
    folder=state/'block-1'
    folder.mkdir(parents=True)
    out=tmp_path/'runs'
    out.mkdir()
    monkeypatch.setattr(queue,'STATE',state)
    monkeypatch.setattr(queue.gear,'ROOT',out)
    monkeypatch.setattr(queue,'native_identity',lambda: {'pid':1})
    return state,folder,out


def mark(out,unit,name,data=None):
    parent=out/unit
    parent.mkdir(exist_ok=True)
    (parent/(name+'.json')).write_text(json.dumps(data or {}))


def test_listed_work_on_both_hosts_and_failure_propagation(paths):
    state,folder,out=paths
    p=block(entry('one'),entry('two',needs=['one']),entry('independent','Spark'),entry('extra',filler=True))
    mark(out,'one','FAILED')
    queue.step(p,'local',folder)
    assert (folder/'two.hold.json').is_file() and not (state/'BLOCK_DONE.json').exists()
    assert not (state/'INTERRUPT.json').exists()
    mark(out,'independent','COMPLETE')
    queue.step(p,'Spark',folder)
    assert not (state/'BLOCK_DONE.json').exists()
    queue.step(p,'local',folder)
    marker=json.loads((state/'BLOCK_DONE.json').read_bytes())
    assert marker['states']=={'one':'failed','two':'held','independent':'complete'}
    queue.step(p,'local',folder)
    assert json.loads((state/'BLOCK_DONE.json').read_bytes())==marker


def test_filler_only_block_has_no_completion_wake(paths):
    state,folder,out=paths
    mark(out,'extra','COMPLETE')
    queue.step(block(entry('extra',filler=True)),'local',folder)
    assert not (state/'BLOCK_DONE.json').exists()


@pytest.mark.parametrize('disk,code,interrupt',[(100,12,False),(100,13,True),(19,12,True)])
def test_interrupt_is_latched_to_its_block(paths,disk,code,interrupt):
    state,folder,out=paths
    i=entry('job','Spark')
    mark(out,'job','FAILED')
    mark(out,'job','RESOURCE_FLOOR',{'resources':{'disk_free_GiB':disk}})
    (folder/'job.exit.json').write_text(json.dumps({'native':code}))
    queue.step(block(i),'Spark',folder)
    signal=state/'INTERRUPT.json'
    assert signal.exists()==interrupt
    if interrupt:
        saved=signal.read_bytes()
        queue.event(block(i),entry('second'),'sealed native exit 13')
        assert signal.read_bytes()==saved


def test_original_trait_pilot_cannot_start_without_target_fixture():
    with pytest.raises(ValueError,match='target-image rehearsal'):
        sealed.verified_target(dict(card='TRT1',invocation_kind='research'))
