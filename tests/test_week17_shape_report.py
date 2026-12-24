"""The joined diagnostic must be verifiable without any live checkpoint."""
from copy import deepcopy
import csv
import io

import pytest
from runners.drive.cards.week15 import digest
from runners.stage14.common import freeze,read
from runners.drive.cards import week17_shape as shape
from tools import week17_shape_report as report


def synthetic():
    cells = []
    for (label,dose),n in zip(report.WORLDS,[12,8,93,165,190]):
        for i in range(200):
            result = {f:.005 for f in shape.FIELDS}
            result.update({f+"_lower":.003 if i<n else 0. for f in shape.FIELDS})
            cells.append(dict(world=label,dose=dose,index=i,result=result,cpu=1.))
    rows,checks = shape.summarize(cells)
    return cells,dict(unit=shape.UNIT,sample=1000,rows=rows,checks=checks)


def test_release_requires_both_banks(tmp_path,monkeypatch):
    monkeypatch.setattr(report.w,'completed',lambda key:tmp_path)
    def missing(*args):
        raise ValueError("no reducer yet")
    monkeypatch.setattr(shape,'terminal',missing)
    monkeypatch.setattr(report,'proof',lambda *args:pytest.fail("opened a partial result"))
    with pytest.raises(ValueError,match="no reducer"):
        report.prepare()


def test_receipt_counts_and_replay(tmp_path,monkeypatch):
    cells,out = synthetic()
    counts = report.joined_counts(cells,out)
    misses = report.audit(counts,out["checks"])
    assert not any(misses.values())
    with pytest.raises(ValueError):
        report.joined_counts(cells[:-1]+cells[:1],out)
    with pytest.raises(ValueError):
        report.joined_counts(cells[:-1],out)
    wrong = deepcopy(out)
    wrong["checks"]["transfer"]["checks"]["pooled"] = False
    with pytest.raises(ValueError):
        report.audit(counts,wrong["checks"])
    x = dict(original=counts,uneven=counts,original_misses=misses,uneven_misses=deepcopy(misses))
    spec,body,record = report.render(x)
    assert "unchanged" in spec["verdict"]
    assert len(list(csv.DictReader(io.StringIO(body.decode()))))==30
    x["uneven_misses"]["diary"] = ["recovery"]
    spec,body,record = report.render(x)
    assert "withhold" in spec["basis"].lower()
    # Model a self-contained repository even when TEMP is on a different drive.
    monkeypatch.setattr(report.rr,"ROOT",tmp_path)
    monkeypatch.setattr(report.rr,"OUT",tmp_path)
    (tmp_path/(report.KEY+".csv")).write_bytes(body)
    rows = report.rr.rows_for(report.KEY,spec,{})
    assert "50,215" in report.rr.render(report.KEY,spec,rows)
    assert spec["headline"] in {row["quantity"] for row in rows}


def test_count_parent_from_105_chunks(tmp_path):
    unit = "W17-"+report.BASE
    def model(label,dose,index,rng):
        hit = bool(index<dict(domains=12,halo=8,small=92,medium=165,large=180)[label])
        return dict(call=hit,transfer_call=int(hit),diary_call=int(hit))
    original = shape.cal.b.run(unit,tmp_path,"token",False,report.WORLDS,model,
                               shape.cal.conclude,"fixture only")
    counts = report.parent_counts(tmp_path,original,"token")
    assert counts["transfer"]==counts["diary"]==counts["joint"]==[12,8,92,165,180]
    assert not any(report.audit(counts,original["decision"]["checks"]).values())
    with pytest.raises(ValueError):
        report.parent_counts(tmp_path,original,"stale token")


def test_full_shape_join_on_invented_data(tmp_path,monkeypatch):
    # The production reducer reads all three partitions. No real source is involved.
    cells,out = synthetic()
    layout = tmp_path/"lengths.json"
    freeze(layout,dict(operator=shape.filehash(shape.__file__),source=shape.SOURCE.stem,
                       people=2272,total=64810,eligible=1645,social=30586,tasks=19629,
                       frequencies=[[30,780],[31,865]]))
    monkeypatch.setattr(shape,"LAYOUT",layout)
    monkeypatch.setattr(shape,"terminal",lambda part:tmp_path/part)
    for j,part in enumerate(shape.PARTS):
        d = tmp_path/part
        freeze(d/"COMPLETE.json",dict(review=str(j)))
        for label,dose,index in shape.schedule(j):
            rec = cells[200*report.WORLDS.index((label,dose))+index]
            freeze(d/f"cell-{label}-{index:03d}.json",
                   dict(rec,unit=part,token=str(j),sha=digest(rec["result"])))
    result = shape.assemble(shape.UNIT,tmp_path,"test")
    assert shape.assemble(shape.UNIT,tmp_path,"test",replay=True)==result
    assert result["rows"]==out["rows"] and result["checks"]==out["checks"]
    with pytest.raises(ValueError):
        shape.assemble(shape.UNIT,tmp_path,"wrong",replay=True)
