"""A block can finish between returns and still needs a permanent entry."""
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from tools import week11_block as block
from runners.stage14.common import atomic, filehash, read


@pytest.fixture
def outgoing(tmp_path, monkeypatch):
    state = tmp_path / "state"
    design = tmp_path / "design"
    raw = tmp_path / "raw" / "week11"
    watch = tmp_path / "watch"
    first = state / "block-1"
    second = state / "block-2"
    for folder in (first, second, design, raw / "example", watch):
        folder.mkdir(parents=True)
    monkeypatch.setattr(block, "ROOT", tmp_path)
    monkeypatch.setattr(block.queue, "STATE", state)
    monkeypatch.setattr(block.queue, "DESIGN", design)
    monkeypatch.setattr(block.queue.gear, "ROOT", raw)
    monkeypatch.setattr(block.queue.gear, "balance", lambda: (0, {}, 0))
    monkeypatch.setattr(block.watch, "STATE", watch)

    unit = dict(unit="example", lane="local", filler=False, command=["python"], report=None)
    times = dict(armed="2026-12-10T18:00:00+00:00", deadline="2026-12-11T00:00:00+00:00")
    atomic(first / "plan.json", dict(block=1, units=[unit], **times))
    atomic(second / "plan.json", dict(block=2, units=[], **times))
    atomic(state / "active.json", dict(block=1, sha256=filehash(first / "plan.json")))
    atomic(watch / "watch.json", dict(block_mode=True, paths=[]))
    atomic(raw / "example" / "COMPLETE.json", dict(unit="example", verified=True))
    marker = dict(block=1, at="2026-12-10T18:02:34+00:00", states={"example": "complete"})
    atomic(first / "done-record.json", marker)
    atomic(state / "BLOCK_DONE.json", marker)
    return state, design / "BLOCK_STATE.json"


@pytest.mark.parametrize("previously_listed", [True, False])
def test_handoff_records_completion_before_switching(outgoing, previously_listed):
    state, history = outgoing
    if previously_listed:
        stale = {"units": [{"unit": "example", "state": "running"}]}
        atomic(history, {"campaign": "test", "blocks": {"1": stale}})
    block.pin(2, [], [])
    ended = read(history)["blocks"]["1"]
    assert ended["completed_utc"] == read(state / "block-1/done-record.json")["at"]
    assert ended["block_done_sha256"] == filehash(state / "block-1/BLOCK_DONE.json")
    assert ended["units"][0]["state"] == "complete"
    assert read(state / "active.json")["block"] == 2
    block.pin(2, [], [])
    assert read(history)["blocks"]["1"] == ended


def test_failed_snapshot_keeps_original_wake_and_plan(outgoing, monkeypatch):
    state, _ = outgoing

    def fail_snapshot():
        raise OSError("Could not write the inventory")

    monkeypatch.setattr(block, "snapshot", fail_snapshot)
    with pytest.raises(OSError):
        block.pin(2, [], [])
    assert read(state / "active.json")["block"] == 1
    assert filehash(state / "BLOCK_DONE.json") == filehash(state / "block-1/done-record.json")
