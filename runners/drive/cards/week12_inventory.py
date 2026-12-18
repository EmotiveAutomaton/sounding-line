"""HARD census from terminal rows and explicitly registered comparisons.

DESIGN CHECK. LESSONS 2 to 5. Under either hypothesis inventory membership
is fixed by the reported row, never a single favourable coefficient within
an inconclusive row. Missing inputs close a fit. Changed pins block it.
"""
from pathlib import Path
from runners.stage14.common import REPO,read,filehash
from . import week12 as w
from .week11_r44_common import summary,check

PRIOR = REPO/'results/phase_2_4_stage_15/WEEK11'
REVIEWS = REPO/'.agent-state/drive-20261209/week11/reviews'
AQ = REPO/'docs/exchange/WEEK11_AQ14.md'
# First-play projections ADP1 and MD1 cannot support a split across days.
DIARIES = ('S15-W6-LB4','S15-W6-LD1','S15-W6-PRD1','S15-W7-ATL','SL-ES1','T21','T91','SL-TR1')


def members():
    for path in sorted(PRIOR.glob('UNUL-*.json')):
        row = read(path)
        if row['aggregate']['decision']=='kept':
            cells = row['aggregate']['cells']
            fields = [c['name'] for c in cells] if isinstance(cells,list) else ['registered estimate']
            yield path,row,fields
    for code in ('0057','0056'):
        for tag,fields in [('T21',['split','gain']),('T91-rank',['excess share'])]:
            p = PRIOR/(tag+'-'+code+'.json')
            lines = [s for s in AQ.read_text(encoding='utf8').splitlines()
                     if 'W11-'+p.stem+'.md' in s and ' | Registered | met | ' in s]
            if len(lines)!=len(fields):
                raise ValueError('AQ14 roster differs for '+p.stem)
            yield p,read(p),fields


def review(row):
    f = REVIEWS/(row['attempt']+'.json')
    receipt = w.c.ROOT/row['attempt']/'COMPLETE.json'
    if filehash(receipt)!=row['terminal_sha256'] or filehash(f)!=read(receipt)['review_sha256']:
        raise ValueError('Historical review differs')
    return f


def sources(row):
    pins = read(review(row))['pins']
    return {Path(p):h for p,h in pins.items() if not p.endswith(('.py','.md','.pdf'))
            and not Path(p).name.startswith('PREFLIGHT_')}


def design(u):
    files = [AQ,*PRIOR.glob('UNUL-*.json')]
    for p,r,_ in members():
        files.extend([p,review(r)])
    return w.plan('Retained UNUL rows and met AQ14 registered comparisons, source census',
                  {},cap=1800,peak=1,extra=files)


def fixture():
    assert not any(k.startswith(DIARIES) for k in ('S15-W8-ADP1-R48','SL-MD1'))
    assert 'SL-TR1-carry'.startswith(DIARIES)
    groups = list(members())
    assert sum(p.stem.startswith('UNUL-') for p,_,_ in groups)==28
    assert sum(len(v) for p,_,v in groups if not p.stem.startswith('UNUL-'))==6
    return dict(retained_reports=28,met_comparisons=6,unique_reports=len(set(p for p,_,_ in groups)))


def run(u,d,mode):
    rows = []
    visited = {}
    for path,r,calls in members():
        tag = path.stem.removeprefix('UNUL-')
        paths = sources(r)
        if not paths:
            raise ValueError('No review inputs for '+tag)
        for p in paths:
            if p not in visited:
                visited[p] = p.is_file()
        missing = sum(not visited[p] for p in paths)
        source = read(review(r))['source']
        for i,call in enumerate(calls):
            key = tag + ('-c'+str(i+1) if len(calls)>1 else '')
            rows.append(dict(key=key,report=path.stem,call=call,source=source,component=i,
                             input_files=len(paths),missing_files=missing,held=not missing,
                             status='closed, source absent' if missing else 'present, rehash before fit',
                             replay=not missing,halves=not missing,early=not missing and tag.startswith(DIARIES)))
    if len(set(r['key'] for r in rows))!=len(rows):
        raise ValueError('Duplicate fit')
    summary(d,u,decision='inventory',rows=rows,files=len(visited),reports=len(set(r['report'] for r in rows)),
            counts={key:sum(bool(r[key]) for r in rows) for key in ['replay','halves','early']},
            limit='Presence checks the historical input files on this host. It does not validate a fit or establish that dates or person keys are usable.')
