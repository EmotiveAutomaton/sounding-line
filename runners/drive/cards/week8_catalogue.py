"""Bind original diary assessments to their own source and terms entries.

The source and science bytes and the native replay remain independently pinned.
Changes to another archive entry cannot invalidate this diary's registration.
"""
from pathlib import Path

from . import week8_nky1, week8_pbk2, week8_sad1, week8_diary_items as diary
from runners.stage14.common import read,freeze,filehash

SUFFIX='-catalogue-v2'
UNITS={mod.PREFIX+m+SUFFIX:(name,mod,m) for name,mod,roster in
       [('SAD1',week8_sad1,diary.SAD),('NKY1',week8_nky1,week8_nky1.FEELINGS),('PBK2',week8_pbk2,diary.PLAY)]
       for m in roster}
STATE=diary.gear.REPO/'.agent-state/drive-20261127/week8'


def scope(member):
    root=diary.week8_adm2.data_root()
    out={}
    for filename in ('REGISTRY.json','REPORTING_R48_INDEX.json'):
        row,=[r for r in read(root/'_registry'/filename)['sources'] if r['slug']=='openesm-'+member]
        out[filename]=row
    return out


def capsule(member):
    return STATE/'source-entries'/('diary-'+member+'-v2.json')


def design(unit):
    _,mod,member=UNITS[unit]
    base=unit.removesuffix(SUFFIX)
    info=mod.design(base)
    root=diary.week8_adm2.data_root()
    scoped=scope(member)
    proof=capsule(member)
    freeze(proof,scoped)
    registry_files={root/'_registry'/k for k in scoped}
    rights=scoped['REPORTING_R48_INDEX.json']
    terms=(root/rights['card']).resolve()
    terms.relative_to(root.resolve())
    if rights['r48_class']!='P' or filehash(terms)!=rights['card_sha256']:
        raise ValueError('Diary rights entry does not bind')
    original=STATE/'reviews'/(base+'.json')
    previous=read(original)
    if previous['card']!=UNITS[unit][0] or previous['unit']!=base:raise ValueError('Original unit differs')
    pins={p:h for p,h in previous['pins'].items() if Path(p) not in registry_files}
    if any(filehash(p)!=h for p,h in pins.items()):raise ValueError('Original non-catalogue input changed')
    info['inputs']=[p for p in info['inputs'] if p not in registry_files]+[terms,proof,original,Path(mod.__file__),Path(__file__)]
    info['expected']={**info['expected'],terms:rights['card_sha256']}
    return info


def fixture_for(unit):
    _,mod,member=UNITS[unit]
    if read(capsule(member))!=scope(member):raise ValueError('A reviewed source entry changed')
    return dict(original=mod.fixture(),source_and_terms_bound=True)


def run(unit,d,mode):
    _,mod,member=UNITS[unit]
    pinned=read(capsule(member))
    if scope(member)!=pinned:raise ValueError('A reviewed source entry changed before measurement')
    mod.run(unit.removesuffix(SUFFIX),d,mode)
    if scope(member)!=pinned:raise ValueError('A reviewed source entry changed during measurement')


def check(unit,d):
    _,mod,member=UNITS[unit]
    if scope(member)!=read(capsule(member)):raise ValueError('Source and terms receipt changed')
    return mod.check(unit.removesuffix(SUFFIX),d)
