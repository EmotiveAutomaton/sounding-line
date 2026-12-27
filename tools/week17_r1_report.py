"""File one reviewed R1 synthetic reserve. Never refresh the protected roster here."""
import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards.week15 import require
from runners.drive.cards.week17_r1_precision import interval, curves
from runners.stage14.common import filehash, read
from tools import r48_reports as rr, week17_index
from tools.week11_reports import field, save

KEY = 'W17-R1-DEEP-1000-BANKS'
STAGE = ROOT / 'results/phase_2_4_stage_15'
RAW = STAGE / 'raw/drive-week17-20261223' / (KEY + '-repair1')
PUBLIC = STAGE / 'WEEK17'
STATE = ROOT / '.agent-state/drive-20261223/week17'
REVIEW = '93d6443060954dcfef1c2e3beb89f08f5333c939a03624d35a1de1200ed61cee'


def write_table(path, rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rr.FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    data = out.getvalue().encode()
    require(not path.exists() or path.read_bytes() == data, 'Changed release')
    if not path.exists():
        path.write_bytes(data)


def checked():
    audit = STATE / 'inspections/r1-terminal-d395bb6351861290f473b4c3.json'
    require(filehash(audit) == REVIEW, 'Review drift')
    a = read(audit)
    done = read(RAW / 'COMPLETE.json')
    result = read(RAW / 'RESULT.json')
    require(done['unit'] == a['unit'] == result['unit'] == KEY and done['verified']
            and done['status'] == 'COMPLETE' and a['synthetic_only'] and a['replay']
            and filehash(RAW / 'COMPLETE.json') == a['events']['d395bb6351861290f473b4c3']
            and filehash(RAW / 'RESULT.json') == a['record'] == done['result_sha256']
            and filehash(RAW / 'CHECKS.json') == a['checks'] == done['checks_sha256']
            and filehash(RAW / 'COST.json') == done['cost_sha256']
            and filehash(RAW / 'cell-predecessors.json') == a['prior'] == result['prior'],
            'Review or terminal mismatch')
    check = read(RAW / 'CHECKS.json')
    require(check['replayed'] and len(check['files']) == a['inventory'] == 19201,
            'Incomplete inventory')
    parents = read(RAW / 'cell-predecessors.json')
    base = parents['continuations']
    require(len(base['worlds']) == len({(x['bank'], x['world']) for x in base['worlds']}) == 97
            and curves(base['worlds']) == base['curves'] and len(base['curves']) == 368,
            'Incorrect independent recovery grid')
    for x in base['worlds']:
        for part in [x, *x['methods'].values()]:
            require(part['selected']['calls'] + part['independent']['calls'] == part['combined']['calls']
                    and [part[k]['panels'] for k in ('selected', 'independent', 'combined')] == [200,800,1000],
                    'Mixed selection and replication')
    return a, done, parents['settings'], result['rows'], check['files']


def proportion(q, calls, n):
    b = interval(calls, n)
    return field(q, b['rate'], n, b['low'], b['high'], 'control', calls, 'panels')


def tables(settings, extra, hashes):
    require(len(settings) == len({s['unit'] for s in settings}) == 407 and
            len(extra) == len({r['label'] for r in extra}) == 192, 'Missing condition')
    rows = []
    methods = []
    for item in settings:
        r, = item['rows']
        n = r['panels']
        c = r['counts']
        require(n == 1000 and c == interval(c['calls'], n), 'Changed interval')
        label = item['unit'].removeprefix('W17-R1-')
        rows.append(proportion(label, c['calls'], n))
        if r['bank'] == 'DERIVE-2':
            for m in range(1, 16):
                tag = f'M{m:02d}'
                hits = n * r['diagnostics'][tag + '_call']['mean']
                require(abs(hits - round(hits)) < 1e-8, 'Fractional method count')
                methods.append(proportion(f'{label} {tag}', round(hits), n))
    require(len(methods) == 3600 and sum(s['rows'][0]['level'] is None for s in settings) == 19,
            'Missing method or repeat')
    support = []
    for r in extra:
        label = r['label']
        trials = []
        for start in range(0, 1000, 10):
            p = RAW / f'cell-ldle-{label}-{start:04d}.json'
            require(filehash(p) == hashes[p.name], 'Addendum checkpoint changed')
            chunk = read(p)
            require(chunk['label'] == label and chunk['start'] == start
                    and len(chunk['trials']) == 10, 'Misplaced chunk')
            trials.extend(chunk['trials'])
        calls, supported, estimable = r['calls'], r['supported'], r['estimable']
        require(0 <= calls <= estimable <= supported <= r['panels'] == len(trials) == 1000
                and calls == sum(t['call'] for t in trials)
                and supported == sum(t['supported'] for t in trials)
                and estimable == sum(t.get('estimable', t['supported']) for t in trials),
                'Denominator drift')
        imbalance = sum(t.get('imbalance', 0) > 0 for t in trials)
        q = 'NONFUNG-' + label
        support.append(proportion(q + ' all', calls, 1000))
        if estimable:
            support.append(proportion(q + ' estimable only', calls, estimable))
        for k, v in [('unsupported', 1000 - supported), ('imbalanced', imbalance), ('estimable', estimable)]:
            support.append(field(q + ' ' + k, v, 1000, kind='support', unit='panels'))
    return rows, methods, support


def build():
    a, done, settings, extra, hashes = checked()
    rows, methods, support = tables(settings, extra, hashes)
    originals = {x['label']: x for x in extra if x['label'].endswith('-original')}
    require(len(originals) == 12 and originals['2b-fatigue-original']['calls'] ==
            originals['2b-preceding-original']['calls'] == 54 and
            [originals[k+'-middle-original']['calls'] for k in ('3','4')] == [44,71],
            'Summary drift')
    coverage = [
        field('Unchanged worlds with 800 fresh panels each', 97, 97, kind='support', unit='worlds'),
        field('Reliability laws with complete replay', 388, 388, kind='support', unit='settings'),
        field('Original measurement with 5,000 draws', 19, 19, kind='support', unit='settings'),
        field('Additional controls with all histories accounted for', 192, 192, kind='support', unit='settings')]
    public = coverage + support + rows
    table = rr.OUT / (KEY + '.csv')
    detail = rr.OUT / (KEY + '-methods.csv')
    write_table(table, public)
    write_table(detail, methods)
    dest = PUBLIC / (KEY[4:] + '.json')
    rec = dict(scope='synthetic', completed=done['at'], review=done['review'],
               terminal_sha256=filehash(RAW/'COMPLETE.json'), checks_sha256=a['checks'],
               inventory=a['inventory'], retained_chunks=a['prefix'], review_sha256=REVIEW,
               table_sha256=filehash(table), methods_sha256=filehash(detail),
               predecessor_and_attempt_cpu_seconds=a['costs'], final_inventory_cpu_seconds=a['cpu_seconds'],
               interrupted_cost_is_lower_bound=True, original_gates_unchanged=True,
               eligible_banks=9, independent_continuations=97, additional_settings=407,
               addendum_settings=192, missing_arm_histories=sum(map(len,a['unsupported'].values())))
    require(not dest.exists() or read(dest) == rec, 'Changed receipt')
    save(dest, rec)
    q = 'How often do the controls detect a planted difference when the measurements get noisier?'
    s = dict(week=17, question=q, short=q, record=dest.relative_to(ROOT).as_posix(),
             prediction='A useful check should rarely call an effect under the null and recover it more often as the planted dose rises. The original addendum requires 85% recovery at the middle dose.',
             source='Constructed panels only. Nine banks qualified for continuation. The two held leads retain their places.',
             sample='For each original setting we kept the first 200 draws separate from 800 fresh panels. Each sensitivity and addendum row used 1,000 panels. Shared histories make comparisons dependent.',
             method=('We tested four measurement reliabilities (60 to 90 percent) and repeated 19 lead settings at the original reliability. Lead sensitivities used 5,000 group draws. '
                     'The addendum used 2,000. The suffix r gives reliability in percent and w gives the matching width in hundredths of a standard deviation. '
                     'Control rows give the call fraction, pointwise exact 95% binomial interval and number of calls in Observations. Support rows count panels. Imbalance and missing support can overlap. '
                     'An empty estimable subset has no rate. [Separate results for all 15 methods](' + detail.name + ') use the same columns.'),
             verdict='descriptive calibration',
             basis=('At the original matching settings the two middle doses produced 44 and 71 calls in 1,000 attempts. Both fell below 850. '
                    'The two checks of the previous game agreed at 54 calls in 1,000, above the reference of 50. Neither protected family changes.'),
             limit='A low call rate can reflect too few usable matches. Conditioning on estimability changes the question. The selected 200 panels cannot provide an independent check. No human inference follows.',
             headline=coverage[0]['quantity'], status='Synthetic replay complete',
             withheld='Individual simulations and the independent precision review remain local under the registration. No human records entered this run.',
             **{'class':'P'})
    specs = read(rr.SPECS)
    require(KEY not in specs or specs[KEY] == s, 'Existing report differs')
    specs[KEY] = s
    save(rr.SPECS, specs)
    rr.build()
    rr.build(check=True)
    week17_index.build()
    print(len(public), 'rows plus', len(methods), 'method rows')


if __name__ == '__main__':
    build()
