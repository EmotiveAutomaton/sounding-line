"""December 16. Support and calibration prerequisites are checked before each fit.

DESIGN CHECK (2026-12-16)
Failure direction: skipping a failed gate inflates apparent support under the null.
The alternative can also fail if a real contrast falls below the calibrated floor.
The direction of failure is above the requested false alarm rate for lost null cells.
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: under null and alternative a replay with
identical rows and draws reproduces its inputs. Failure direction: independent draws
could enlarge a paired interval and hide real separation. Missing calibrations
would let false passes through.
Verdict bands per arm, exhaustive: exact inputs and complete prerequisites admit,
all other cases hold. A void fit or failed source check never counts as a negative result.
The packet fixes the smaller route (fifths for AQ7) and which descriptions can lapse.
"""
from pathlib import Path
from importlib import import_module
from runners.stage14.common import filehash
from . import week11_r44_common as c, week11_ih as ih

SHEET = c.gear.AUTHORITY.with_name('SHEET_2026-12-16.md')
SHA = 'bdbe7527fab31202ba243f975ba985fcde3d32dd48688be5b961b2cefcdead05'
check = c.check
ORDER = {
    13: 'replay-0057 bind-0056 table-0057 cal-0056 anger-0056 cross-0056 clean-0056 other-0056 halves-0056 gap-0057',
    10: 'count cal-company company-0057 company-check company-person company-all company-0056 company-table company-halves company-near same help',
    7: 'cal even all rating since', 5: 'want-0076 want-next check', 11: 'next first',
    4: 'table domain', 8: 'carry', 14: 'tally', 12: 'cal-0062 rank-0062 cal-0076 rank-0076'}
UNITS = {f'AQ{k}-{suffix}': k for k,group in ORDER.items() for suffix in group.split()}
assert len(UNITS)==40

def key(unit):
    return unit.removeprefix('U10-').split('-retry')[0]

def module(unit):
    tag = key(unit)
    name = {'AQ13-replay-0057':'r44_aq13', 'AQ10-count':'ij_count',
            'AQ13-bind-0056':'ij_bind', 'AQ13-cal-0056':'ij_m1',
            'AQ10-cal-company':'ij_m2'}.get(tag, 'ij_'+str(UNITS[tag]))
    return import_module(f'{__package__}.week11_{name}')

def parent(tag):
    name='U10-'+tag
    for suffix in ('-retry2','-retry1',''):
        if (c.ROOT/(name+suffix)/'COMPLETE.json').is_file():
            return name+suffix
    return name

def cells(tag):
    return c.result(parent(tag))['cells']

def design_for(unit,label,pins,needs,modules=(),cap=7200,peak=2.5):
    if key(unit) not in UNITS or not unit.startswith('U10-'):
        raise ValueError(unit)
    parents=[parent(p) if p.startswith('AQ') else p for p in needs]
    files={Path(__file__):filehash(Path(__file__)), SHEET:SHA,ih.SHEET:ih.SHA, **pins}
    for p in [Path(ih.__file__), c.bundle_file('ops/op_pairs.py'), *[Path(m.__file__) for m in modules]]:
        files[p]=filehash(p)
    for name in parents:
        p=c.ROOT/name/'execute_SUMMARY.json'
        files[p]=filehash(p)
    return c.design_for(label,parents,files,cap=cap,peak=peak)

def finish(d,unit,cells,decision='description',**extra):
    number=UNITS[key(unit)]
    section=SHEET.read_text('utf8').split('### AQ'+str(number)+'.',1)[1].split('\n### ',1)[0]
    limit=section.split('- **Limit.** ',1)[1].splitlines()[0]
    c.summary(d,unit,decision=decision,cells=cells,limit=limit,**extra)
