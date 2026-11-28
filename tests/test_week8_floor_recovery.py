"""A resource-floor restart copies saved evidence and computes only missing work."""
from runners.drive.cards import week8_floor_recovery as recovery
from runners.stage14.common import filehash, freeze, read


def test_atlas_resumes_after_replayed_prefix(tmp_path, monkeypatch):
    monkeypatch.setattr(recovery.gear, 'ROOT', tmp_path)
    previous = tmp_path/recovery.PREVIOUS[recovery.ATLAS]
    directory = tmp_path/recovery.ATLAS
    directory.mkdir()
    order = [('first', 'feeling', 'all'), ('second', 'feeling', 'all'), ('third', 'feeling', 'all')]
    items = {key:key[0] for key in order}
    monkeypatch.setattr(recovery.atlas, 'roster', lambda: ([], order, items))
    monkeypatch.setattr(recovery.atlas.atlas, 'OriginalDiaries', object)
    calls = []

    def measure(reader, item, batch):
        calls.append((reader, item, batch))
        return {'source_halves': {}}

    monkeypatch.setattr(recovery.atlas, 'measure', measure)
    first = previous/'verified_cells/0000.json'
    freeze(first, {'event':'first', 'feeling':'feeling', 'scope':'all', 'source_halves':{}})
    halves = previous/'PRIOR_SOURCE_HALVES.json'
    freeze(halves, {'by_source':{}, 'prior_cells_without_single_source':0})
    # The native process can end between a checkpoint and its progress update.
    freeze(previous/'ATLAS_PROGRESS.json', {'planned':3, 'verified':0})
    freeze(directory/'LOCAL_REVIEW.json', {'pins':{str(p):filehash(p) for p in (first,halves)}})
    recovery.run(recovery.ATLAS, directory, 'execute')
    assert [(item,batch) for _,item,batch in calls] == [
        ('second',16), ('second',11), ('third',16), ('third',11)]
    assert calls[0][0] is not calls[1][0]
    assert (directory/'verified_cells/0000.json').read_bytes() == first.read_bytes()
    assert read(directory/'ATLAS_COMPLETE.json')['reached'] == {'all':3}


def test_ami_import_and_independent_verification(tmp_path, monkeypatch):
    monkeypatch.setattr(recovery.gear, 'ROOT', tmp_path)
    previous = tmp_path/recovery.PREVIOUS[recovery.AMI]
    directory = tmp_path/recovery.AMI
    directory.mkdir()
    summary = previous/'execute_SUMMARY.json'
    coverage = previous/'execute_COVERAGE.json'
    freeze(summary, {'invented': True})
    freeze(coverage, {'meetings': 171, 'expected': 171})
    freeze(directory/'LOCAL_REVIEW.json', {'pins':{str(p):filehash(p) for p in (summary,coverage)}})
    called = []

    def independent(unit, folder, mode):
        called.append((unit,mode))
        freeze(folder/(mode+'_SUMMARY.json'), {'invented': True})

    monkeypatch.setattr(recovery.meeting, 'run', independent)
    recovery.run(recovery.AMI, directory, 'execute')
    assert not called and (directory/'execute_SUMMARY.json').read_bytes()==summary.read_bytes()
    recovery.run(recovery.AMI, directory, 'verify')
    assert called == [(recovery.PREVIOUS[recovery.AMI], 'verify')]
    sums = recovery.check(recovery.AMI, directory)
    assert sums['verify_SUMMARY.json'] == sums['execute_SUMMARY.json'] == filehash(summary)
