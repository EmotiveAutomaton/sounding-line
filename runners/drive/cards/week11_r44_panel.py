"""Test simultaneous coverage of the four constructs in held public releases."""
from pathlib import Path
from zipfile import ZipFile
import re
import pandas as pd
from runners.stage14.common import read, filehash
from .week8_mng1 import SOURCE as LOCATION

SOURCE = 'NORC General Social Survey 1972–2024 R3a, ESS portal dictionary, RALS released item schema'
GSS = 'gss-1972-2024'
ESS = 'european-social-survey'
RALS = 'rals-generativity-wellbeing'
GROUPS = dict(standing=['rank','rank1','disrspct'], closeness=['rclose'+str(j) for j in range(1,6)],
              mastery=['mygoals'], health=['health','health1'], wellbeing=['happy','satlife'])


def folder(slug):
    return Path(read(LOCATION)['root'])/'open'/slug


def pins(unit):
    valid = pd.DataFrame({'x':[1,None,3], 'y':[1,1,None]})
    assert valid.notna().all(axis=1).sum() == 1
    result = {}
    for slug in (GSS, ESS, RALS):
        p = folder(slug)
        for name in ['SCHEMA.json','CARD.md','SOURCE.json']:
            result[p/name] = filehash(p/name)
        if slug != RALS:
            spec = read(p/'SCHEMA.json')['files'][0]
            result[p.parents[1]/spec['path']] = spec['sha256']
    return result


def bind(unit, directory):
    with ZipFile(folder(GSS)/'raw/GSS_stata.zip') as z:
        path, = [name for name in z.namelist() if name.endswith('.dta')]
        with z.open(path) as f, pd.read_stata(f,iterator=True) as meta:
            labels = meta.variable_labels()
        columns = [c for cols in GROUPS.values() for c in cols if c in labels]
        with z.open(path) as f:
            df = pd.read_stata(f, columns=columns, convert_categoricals=False)
    valid = pd.DataFrame({key:df[[c for c in cols if c in df]].notna().any(axis=1)
                          for key,cols in GROUPS.items()})
    with ZipFile(folder(ESS)/'Datafile.zip') as z:
        book, = [n for n in z.namelist() if n.endswith('.html')]
        html = z.read(book).decode('utf-8',errors='ignore')
    candidates = ['happy','stflife','health','sclmeet','inprdsc','dngval','pplrtrd','flrms']
    matched = [key for key in candidates if re.search(r'\b'+key+r'\b',html,re.I)]
    rals = read(folder(RALS)/'SCHEMA.json')
    joint = int(valid.all(axis=1).sum())
    return dict(decision='Candidate overlap needs item review' if joint else 'No complete public roster verified',
                cells=dict(GSS=dict(candidates=GROUPS, available={c:int(df[c].count()) for c in df},
                                    respondents=len(df), complete=joint),
                           ESS=dict(dictionary_fields=matched, receipt_required=True),
                           RALS=dict(released_columns=rals['files'][0]['column_count'],
                                     constructs=list(rals.get('score_fields',{})))),
                limit='A present item is insufficient without concurrent coverage. The ESS export lacks a release receipt. RALS covers generativity and wellbeing only.')
