"""Synthetic and operational checks for the NR-W1 allocation. No live writes."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from runners.drive.cards import week20_nr_split as r
from runners.drive.cards import week20_run as launcher
from runners.drive.cards import week21_acoustic_split_queue as b


def test_split():
    assert r.fixture() and r.sha(r.RUNNER)==r.RUNNER_SHA
    p = dict(eligible=True, worlds='known')
    for others in ([], ['crema'], ['c3b','ravdess','crema']):
        t = dict(jobs=['c3',*others], prefixes=dict.fromkeys(['c3',*others], p))
        y = r.complement(t,p)
        assert y == dict(jobs=others,prefixes=dict.fromkeys(others,p))
        assert t['jobs'][0]=='c3'
    for bad in (dict(t,jobs=['c3','c3']), dict(t,jobs=others),
                dict(t,prefixes=dict(t['prefixes'],c3=dict(eligible=False)))):
        with pytest.raises(ValueError):
            r.complement(bad,p)
    assert launcher.pins(r)['runners/drive/cards/week21_acoustic_split_queue.py']==r.RUNNER_SHA


def test_new_scheduler_has_only_reviewed_differences():
    orig = r.nr.queue
    before = Path(orig.__file__).read_text().splitlines()
    after = Path(b.__file__).read_text().splitlines()
    # Execution, scheduling, load checks, reduction and monitoring unchanged.
    assert before[before.index('def ranges(shards, jobs):'):] == after[after.index('def ranges(shards, jobs):'):]
    assert dict(orig.plan('ticket','implementation'),version='NR-W1')==b.plan('ticket','implementation')


def test_remote_roster(tmp_path,monkeypatch):
    def put(p,v):
        p.write_text(json.dumps(v))
    monkeypatch.setattr(b,'BASE',tmp_path/'geometry-r1')
    root = tmp_path/'geometry02/control'
    exits = {}
    for k in r.DEPTH.SOURCES:
        d = root/k
        d.mkdir(parents=True)
        put(d/'RESULT.json',dict(eligible=k in ['c3','crema']))
        exits[k] = dict(exit=0,result=r.sha(d/'RESULT.json'))
        put(d/'EXIT.json',exits[k])
    put(root/'BLOCK_DONE.json',dict(exits=exits,ticket=r.DEPTH.PARENT,release=False))
    checked = []
    depth = SimpleNamespace(PARENT=r.DEPTH.PARENT,SOURCES=r.DEPTH.SOURCES,
                            prefix=lambda k,d:dict(worlds=r.local.PREFIX),
                            verify_parent=lambda k,t:checked.append(k))
    b.parents(depth,dict(jobs=['crema'],prefixes={'crema':{}}))
    assert checked==['crema']
    for jobs in (['c3','crema'],[],['a2','crema']):
        with pytest.raises(ValueError):
            b.parents(depth,dict(jobs=jobs,prefixes=dict.fromkeys(jobs,None)))
    depth.prefix=lambda k,d:dict(worlds='changed')
    with pytest.raises(ValueError):
        b.parents(depth,dict(jobs=['crema'],prefixes={'crema':{}}))


def test_exact_ordered_recount(tmp_path,monkeypatch):
    head = tmp_path/'original'
    tail = tmp_path/'tail'
    (head/'c3').mkdir(parents=True)
    tail.mkdir()
    monkeypatch.setattr(r.local,'BASE',head)
    # Exact null caps and both inclusive middle-dose boundaries at all depths.
    cuts = (10,8,130,185,199,154,185,200)
    rows = []
    for j in range(0,2000,20):
        dig = hashlib.sha256()
        counts = [0]*8
        for i in range(j,j+20):
            for a,limit in enumerate(cuts):
                hit = int(i%200 < limit)
                counts[a] += hit
                v = dict(stable=10.,void=.4,corner=.5,tail=.1,leakage=0.,deblur=.3,call=hit)
                item = dict(code=r.DEPTH.ENGINE,source='c3',index=i,arm=a,stats=v)
                raw = json.dumps(item).encode()
                dig.update(hashlib.sha256(raw).digest())
                home = head/'c3' if i<200 else tail
                (home/f'panel{i:04d}.{a}.json').write_bytes(raw)
        if j == 180:
            root,_ = r.DEPTH.collect('c3',head/'c3',0,200,[0]*8,0.)
            prefix = dict(worlds=root,counts=list(cuts),leakage=0.,eligible=True)
        if j>=200:
            rows.append(dict(source='c3',start=j,stop=j+20,parent=root,counts=counts,
                             root=dig.hexdigest(),leakage=0.,human_fold=False,release=False))
    with pytest.raises(ValueError,match='Repeated or missing'):
        r.recount('c3',prefix,tail,rows[:-1])
    with pytest.raises(ValueError,match='Shard drift'):
        r.recount('c3',prefix,tail,[dict(rows[0],root='changed'),*rows[1:]])
    value = r.recount('c3',prefix,tail,rows[::-1])
    assert value['eligible'] and set(value['depths'])=={'200','1000','2000'}
    assert value['depths']['2000']['counts']==[10*v for v in cuts]
    (tail/'panel0200.1.json').rename(tail/'bad')
    with pytest.raises(ValueError,match='census'):
        r.recount('c3',prefix,tail,rows)
