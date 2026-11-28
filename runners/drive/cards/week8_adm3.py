"""First ADM3 unit: verify original open diary tables, their clocks and item inventories.

No participant keys or dates enter the aggregate return. Mixed-schedule items retain
their original assessment type for the subsequent SAD1 pair binding.
"""
import csv
from pathlib import Path

import pandas as pd

from . import week8_gear as gear
from .week8_adm2 import data_root
from tools.week8_atlas_intake import EXAMPLES
from tools.week8_prepare_adm2 import MEMBERS
from runners.stage14.common import freeze, read, filehash

UNIT = 'ADM3-original-diary-inventory'
ROSTER = sorted(set(EXAMPLES) | set(MEMBERS))
MISSING = ['', 'NA', 'NaN', 'nan', 'N/A']


def bindings():
    base = data_root()
    registry = base / '_registry/REGISTRY.json'
    rights = base / '_registry/REPORTING_R48_INDEX.json'
    sources = {r['slug']: r for r in read(registry)['sources']}
    terms = {r['slug']: r for r in read(rights)['sources']}
    inputs = [registry, rights, gear.ADDENDUM, Path(__file__).with_name('week8_adm2.py'),
              gear.REPO/'tools/week8_atlas_intake.py', gear.REPO/'tools/week8_prepare_adm2.py']
    expected = {gear.ADDENDUM: gear.ADDENDUM_SHA256}
    rows = {}
    for member in ROSTER:
        slug = 'openesm-' + member
        source = sources.get(slug, {})
        if (source.get('status') != 'held' or source.get('path') != 'open/' + slug or
                terms.get(slug, {}).get('r48_class') != 'P'):
            rows[member] = {'reason': 'Held open edition and reporting terms did not bind.'}
            continue
        folder = (base / source['path']).resolve()
        info = (base / source['source']).resolve()
        info.relative_to(folder)
        dictionary = folder / 'DOCUMENTED_METADATA.json'
        files = [v for v in read(info)['local_files'] if v['path'].lower().endswith('_ts.tsv')]
        if len(files) != 1 or not dictionary.is_file():
            rows[member] = {'reason': 'A single longitudinal table and its dictionary are required.'}
            continue
        table = (base / files[0]['path']).resolve()
        table.relative_to(folder)
        inputs.extend([dictionary, info, table])
        expected[table] = files[0]['sha256']
        rows[member] = {'table': table, 'dictionary': dictionary}
    return rows, inputs, expected


def design(unit):
    from . import week8_adm3_inventory as supplement
    if unit==supplement.UNIT:
        return supplement.design()
    if unit != UNIT:
        raise ValueError('Unknown inventory unit')
    _, inputs, expected = bindings()
    return dict(inputs=inputs, expected=expected, peak=1.0, cap=5000,
                operations=['execute', 'verify'], source='Open diary originals and provider dictionaries')


def count_clock(frame):
    people = frame['id'].notna()
    count = int(frame.loc[people, 'id'].nunique())
    for key in ('day', 'date', 'datetime'):
        if key not in frame:
            continue
        values = frame[key]
        if key == 'day':
            day = pd.to_numeric(values, errors='coerce')
            valid = day.notna() & (day >= 0) & (day < 10000) & (day == day.round())
        else:
            # Use only unambiguous year-first dates. An ordinal day takes priority.
            iso = values.str.extract(r'^(\d{4}-\d{2}-\d{2})(?:$|[ T])', expand=False)
            day = pd.to_datetime(iso, errors='coerce', format='%Y-%m-%d')
            valid = day.notna()
        if not (people & valid).any():
            continue
        visits = pd.DataFrame({'person': frame.loc[people & valid, 'id'], 'day': day[people & valid]})
        per_day = visits.groupby(['person','day']).size()
        return dict(people=count, clock=key, ordered_people=int(visits.person.nunique()),
                    median_days_per_observed_person=float(per_day.groupby(level=0).size().median()),
                    median_prompt_records_per_person_day=float(per_day.median()),
                    unorderable_records=int((people & ~valid).sum()))
    return dict(people=count, clock=None, reason='No usable documented study day or ISO date.')


def fixture():
    frame = pd.DataFrame({'id':['a','a','a','b','b',None], 'day':['1','1','3','2',None,'8']})
    got = count_clock(frame)
    assert got['people']==2 and got['ordered_people']==2 and got['unorderable_records']==1
    assert got['median_days_per_observed_person']==1.5 and got['median_prompt_records_per_person_day']==1
    frame['day'] = 'not available'
    assert count_clock(frame)['clock'] is None
    frame['date'] = '2026-01-02'
    assert count_clock(frame)['clock']=='date'
    from . import week8_adm3_inventory as supplement
    return dict(constructed=True, day_gaps_preserved=True, missing_clock_checked=True, date_fallback_checked=True,
                **supplement.fixture())


def run(unit, directory, mode):
    from . import week8_adm3_inventory as supplement
    if unit not in (UNIT,supplement.UNIT):
        raise ValueError('Unknown inventory unit')
    if unit==supplement.UNIT and supplement.scope()!=read(supplement.CAPSULE):
        raise ValueError('A reviewed diary source or terms entry changed')
    sources, _, _ = bindings()
    result = {}
    for member, record in sources.items():
        if 'reason' in record:
            result[member] = record
            continue
        features = read(record['dictionary'])['features']
        with record['table'].open(encoding='utf-8-sig', newline='') as f:
            header = next(csv.reader(f, delimiter='\t'))
        names = [f['name'] for f in features]
        if header.count('id') != 1 or names.count('id') != 1:
            result[member] = {'reason':'One original person key could not be bound.'}
            continue
        cols = [k for k in ('id','day','date','datetime') if header.count(k)==1 and names.count(k)==1]
        frame = pd.read_csv(record['table'], sep='\t', dtype='string', usecols=cols, na_values=MISSING)
        # Catalogued field names come from the dictionary. Only the four clock/key
        # columns above are opened for values. Raw responses stay in the data root.
        fields = [dict(field=f['name'], construct=f['construct'], occasion=f['assessment_type'],
                       variable_type=f['variable_type']) for f in features if f['name'] in header
                  and f['assessment_type'] in ('ESM', 'Daily') and f['name'] not in cols]
        result[member] = dict(**count_clock(frame), fields=fields,
                              table_sha256=filehash(record['table']), dictionary_sha256=filehash(record['dictionary']))
    if unit==supplement.UNIT:
        result=supplement.expand(result)
    freeze(directory/(mode+'_INVENTORY.json'),result)


def check(unit, directory):
    paths = [directory/(mode+'_INVENTORY.json') for mode in ('execute','verify')]
    if read(paths[0]) != read(paths[1]):
        raise ValueError('Original-table inventory replay differs')
    return {p.name:filehash(p) for p in paths}
