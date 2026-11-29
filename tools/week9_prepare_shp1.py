"""Freeze public bindings, rehearse original-format surveys, prepare the SHP1 job."""
import csv
import json
import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week8_prepare_sld7 as prior, week9_study_package as tool
from runners.drive.cards import week_gear as gear
from runners.drive.sealed import week9_package as package
from runners.stage14.common import filehash,freeze,read

UNIT='SHP1-three-survey-field-check-v2'
CAP=10000


def prepare():
    base=prior.parent
    sys.path.insert(0,str(base.NATIVE))
    import pyreadstat
    bind=gear.AUTHORITY.with_name('SHP1_BINDING.json')
    fields={w:list(v['full'].values()) for w,v in read(bind)['waves'].items()}
    receipt=Path(read(ROOT/'.agent-state/data_collection_root.json')['root'])/'_handoffs/repo-requests/DC-20261124-02/SLD2_SOURCE.json'
    record=read(receipt)
    if record['slug']!='midus-m1m2m3-surveys' or record['requested_access']!='read-only':
        raise ValueError('Three-survey alias differs')
    pins=[(Path(f['mount_path']).name,f['bytes'],f['sha256']) for f in sorted(record['local_files'],key=lambda x:x['wave'])]
    w7=base.week7_gear.ROOT/'SLD2-marital-role-20261124'
    w8=base.gear.ROOT/'SLD5-loss-comparison'
    p2=w7/'gated-return/purpose.csv'
    p5=w8/'gated-return/purpose.csv'
    if filehash(p2)!=read(w7/'COMPLETE.json')['aggregate'] or filehash(p5)!=read(w8/'COMPLETE.json')['aggregates']['purpose.csv']:
        raise ValueError('Earlier released groups differ')
    config=dict(files=pins,known=prior.counts(p2,True),loss_counts=prior.counts(p5,False),fields=fields)
    test=run_path(str(base.TEST))
    frames,oldcounts=test['panels']()
    # All constructed historical groups have 80 or more members.
    obs,_,_,late=test['study'].membership(frames,oldcounts)
    example=dict(config,known=oldcounts,loss_counts={'1':oldcounts['1-1'],'2':oldcounts['2-1'],
                 '3':oldcounts['3-1'],'4':len(late)},files=[])
    scratch=tool.STATE/'fixtures'/('SHP1-'+uuid4().hex[:10])
    data=scratch/'data'
    data.mkdir(parents=True)
    for i,((name,_,_),df) in enumerate(zip(pins,frames,strict=True),1):
        for group in fields[str(i)]:
            for k in group:
                if k not in df:
                    df[k]=3.
        path=data/name
        pyreadstat.write_sav(df.reset_index().astype(float),str(path))
        example['files'].append((name,path.stat().st_size,filehash(path)))
    node=package.LIB/'week9_shp1.py'
    modules=[*base.MODULES,node,package.LIB/'r48_forms.py']
    def execute(name,config,code):
        out=scratch/name
        out.mkdir()
        script=scratch/(name+'.py')
        script.write_bytes(package.package(node,modules,config,CAP,fixture=True))
        result=subprocess.run([sys.executable,'-B',str(script),str(data),str(out)],
                              env=dict(os.environ,PYTHONPATH=str(base.NATIVE)))
        if result.returncode!=code or (code and any(out.iterdir())):
            raise ValueError('SHP1 constructed check failed: '+name)
        return out
    out=execute('complete',example,0)
    tool.gate(out)
    with (out/'rosters.csv').open(newline='') as f:
        rows=list(csv.DictReader(f))
    if [int(r['n']) for r in rows]!=[len(frames[0])]*4:
        raise ValueError('Constructed complete-case counts differ')
    wrong=json.loads(json.dumps(example))
    wrong['fields']['2'][2].append('ABSENT_CONSTRUCTED_FIELD')
    execute('absent',wrong,33)
    # Exercise exact finite-census fallback and reject small populations through
    # the same installed selector, without exporting a fabricated support count.
    mod=run_path(str(node))
    from independent_release import SealedFailure as SelectorRefusal
    small=frozenset(range(9))
    try:
        mod['release']([small]*3,small,[])
    except SelectorRefusal as exc:
        if exc.code!=12:raise
    else:
        raise ValueError('Unsafe constructed roster passed')
    proof=scratch/'REHEARSAL.json'
    freeze(proof,dict(forms=['fine','coarse','summary'],distinct_people_checked=True,
        evidence=['three original-layout SPSS tables','four exact census counts','historical comparison memberships',
                  'absent public schema field','small roster withheld','installed gate and source replay'],
        counted_fixture=len(frames[0]),verified_table=filehash(out/'rosters.csv')))
    extra=[bind,gear.AUTHORITY.with_name('SHP1.md'),Path(__file__),Path(prior.__file__),
           Path(base.__file__),base.TEST,receipt,p2,p5,w7/'COMPLETE.json',w8/'COMPLETE.json',
           package.RELEASE,package.SUPPORT,Path(package.__file__),*modules]
    return tool.admit(UNIT,'SHP1',record['slug'],CAP,['rosters.csv'],
                      package.package(node,modules,config,CAP),proof,extra)


if __name__=='__main__':
    print(UNIT,prepare())
