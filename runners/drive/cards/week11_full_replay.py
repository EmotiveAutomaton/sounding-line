"""Run the nine bundled made worlds unchanged and retain the comparator's verdicts."""
import os
from pathlib import Path
import re
import subprocess
import sys

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle


TALLY = re.compile(r'replay of (\d+) made worlds: (\d+) tables identical, (\d+) within one run, (\d+) differ, (\d+) scripts failed')
TABLE = re.compile(r'(pf_[\w.-]+\.txt): (identical|within one run|differs)\b.*')


def parse(lines):
    matches = [TALLY.fullmatch(line) for line in lines if line.startswith('replay of ')]
    if len(matches)!=1 or matches[0] is None:
        raise ValueError('The bundle comparator did not return a complete tally')
    scripts, same, close, different, failed = map(int,matches[0].groups())
    tables = []
    for line in lines:
        m=TABLE.fullmatch(line)
        if m:
            tables.append(dict(table=m[1],reading=m[2],line=line))
    observed = [sum(t['reading']==s for t in tables) for s in ('identical','within one run','differs')]
    if observed!=[same,close,different] or len(set(t['table'] for t in tables))!=len(tables):
        raise ValueError('Individual table dispositions differ from the printed tally')
    return dict(scripts=scripts,identical=same,within_one_run=close,different=different,failed=failed,tables=tables)


def fixture():
    lines=['pf_a.txt: identical (1 s)','pf_b.txt: within one run: check (2 s)',
           'pf_c.txt: differs: one cell (3 s)',
           'replay of 3 made worlds: 1 tables identical, 1 within one run, 1 differ, 0 scripts failed']
    sample=parse(lines)
    assert sample['different']==1 and len(sample['tables'])==3
    try:
        parse(lines[1:])
    except ValueError:
        return dict(individual_outcomes_preserved=True, missing_table_rejected=True)
    raise ValueError('Fixture accepted a missing comparison')


def design():
    pins=bundle.materialize()
    tool=bundle.BASE/'tools42/replay.py'
    if tool not in pins or len(list(bundle.BASE.glob('pf_*.py')))!=9:
        raise ValueError('Expected the pinned nine-world replay package')
    return dict(inputs=[*pins,Path(__file__),Path(bundle.__file__)],expected=pins,
                operations=['execute'],cap=32000,peak=4.,source='Nine original Round 42 made worlds in the supplied bundle')


def run(directory):
    out=directory/'execute_replay.txt'
    scratch=(directory/'scratch').resolve()
    scratch.mkdir(exist_ok=True)
    env=dict(os.environ,PF_PROCS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONIOENCODING='utf-8',
             TEMP=str(scratch),TMP=str(scratch))
    with out.open('wb') as fout, (directory/'replay.stderr.log').open('wb') as ferr:
        proc=subprocess.run([sys.executable,'-B','-u',str(bundle.BASE/'tools42/replay.py'),
                             '--all','--bundle',str(bundle.BASE)],env=env,cwd=directory,stdout=fout,stderr=ferr)
    result=parse(out.read_text('utf8').splitlines())
    if result['scripts']!=9 or result['failed'] or proc.returncode!=int(result['different']>0):
        raise ValueError('One or more bundled made worlds failed; the original comparator output is retained')
    atomic(directory/'execute_SUMMARY.json',dict(unit='CAL4-replay',comparator_exit=proc.returncode,**result))


def check(directory):
    path=directory/'execute_SUMMARY.json'
    output=directory/'execute_replay.txt'
    expected=parse(output.read_text('utf8').splitlines())
    record=read(path)
    if record['unit']!='CAL4-replay' or any(record[k]!=v for k,v in expected.items()):
        raise ValueError('The replay report differs from the comparator')
    return {f.name:filehash(f) for f in (path,output)}
