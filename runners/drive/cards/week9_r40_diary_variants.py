"""Fixed diary sensitivity, split-roster and overnight variants on the Round 40 roster.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§2, 3 and 5.
Under the null, a change in held-out fraction or roster can move an interval
across zero by chance. Under the alternative, a registered direction can
persist. These checks are descriptive. The original bar is applied in every
variant. Verdict bands per arm, exhaustive: preserve met, missed, undecided,
and explicitly unsupported cells. Missing occasions retain their clock positions.
"""
from hashlib import sha256
from pathlib import Path

import pandas as pd

from runners.stage14.common import read
from . import week9_r40 as common, week9_r40_diaries as diary, week9_r40_status_clock as clock
from . import week9_set10 as shelf


def units():
    rows = {}
    for member in ('0039', '0064', '0072'):
        for fraction, label in ((.25, 'quarter'), (.5, 'half')):
            rows[f'SEN1-INV2-{member}-{label}'] = ('INV2',member,21,dict(heldout_share=fraction))
    rows['SEN1-INV2-0039-days28'] = ('INV2','0039',28,{})
    for member, nights in [('0056',10), ('0057',6)]:
        rows[f'SEN1-INV3-{member}-10occasions'] = ('INV3',member,0,dict(minimum_occasions=10))
        rows[f'SEN1-INV4-{member}-{nights}nights'] = ('INV4',member,0,dict(minimum_nights=nights))
        rows[f'INV7-all-feelings-{member}'] = ('INV4',member,0,{})
    for card, member in [('INV2','0039'), ('INV3','0056'), ('INV4','0056')]:
        for half in (0,1):
            rows[f'HLF1-{card}-{member}-half{half}'] = (card,member,21 if card=='INV2' else 0,{})
    return rows


def fields(unit, original, member):
    if not unit.startswith('INV7-'):
        return diary.fields(original,member)
    # Take the bound fields from the verified SET10 receipt and their previously registered roles.
    receipt = read(common.gear.ROOT / ('SET10-valid-clock-'+member) / 'execute_SUMMARY.json')
    bound = set(receipt['counts']['missing'])
    catalog = pd.read_csv(shelf.FIELDS, dtype=str).fillna('')
    keep = catalog.diary.eq(member) & catalog.registered_roles.str.contains(r'(?:^|, )feeling \(')
    return sorted(set(catalog.loc[keep, 'provider_field_code']).intersection(bound) | set(diary.ITEMS[member][:3]))


def design(unit):
    original,member,days,options = units()[unit]
    names = fields(unit,original,member)
    _,_,files,pins = diary.items.binding(member,names)
    parent = original+'-'+member+('-days21' if original=='INV2' else '')
    if original=='INV4':
        parent += '-all-prompts'
    extras = [Path(__file__), Path(diary.__file__), Path(clock.__file__), Path(diary.clocks.__file__)]
    if unit.startswith('INV7-'):
        extras += [shelf.FIELDS, common.gear.ROOT/('SET10-valid-clock-'+member)/'execute_SUMMARY.json']
    return common.design('Registered openESM diary ratings and answer clock', [*files,*extras],pins,
                         14000 if unit.startswith('INV7-') else 4500, 2.4, [diary.OPERATORS[original]], [parent])


def id_half(value):
    return sha256(str(value).encode('utf8')).digest()[0] % 2


def fixture():
    sample = ['0001','01','X','0001']
    assert [id_half(i) for i in sample] == [int(sha256(i.encode()).hexdigest()[:2],16)%2 for i in sample]
    assert id_half(sample[0]) == id_half(sample[-1])
    return clock.fixture() | dict(original_id_bytes_preserved=True)


def run(unit,directory,mode):
    original,member,days,options = units()[unit]
    names = fields(unit,original,member)
    if member in ('0056','0057'):
        table = diary.items.binding(member,names)[0]
        raw = pd.read_csv(table,sep='\t',usecols=[*diary.clocks.CLOCKS,*names],dtype={'id':str})
        frame = clock.prepare(raw,names,diary.items.BOUNDS[member])
    else:
        frame = diary.frame_for(member,names)
    if unit.startswith('HLF1-'):
        frame = frame.loc[frame.id.map(id_half).eq(int(unit[-1]))].copy()
    if unit.startswith('INV7-'):
        options = dict(feelings=names)
    label = original+'-'+member+(f'-days{days}' if days else '')
    counts = dict(member=member,people=frame.id.nunique(),occasions=len(frame),
                  person_days=len(frame[['id','ordinal']].drop_duplicates()))
    common.finish(directory, counts, fixture(), diary.readings(original,label,member,frame,**options))
