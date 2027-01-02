"""Read-only audit of synthetic Week 20 transfer, atlas and readout tests.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
from . import week20_run as runner
from . import week20_acoustic_drill as acoustic
from . import week20_transfer_rehearsal as transfer
from .week20_source import completed
from .week20_run import read, sha, LOCAL, STAGE, need, DESIGN


def receipt(tag, module, args):
    d = LOCAL / tag
    _, rec = runner.verify(d)
    result = completed(tag)
    final = read(d / 'BLOCK_DONE.json')
    launch = read(d / 'START.json')
    worker = read(d / 'NATIVE.json')
    owner = read(d / 'OWNER.json')
    usage = read(d / 'EXECUTE_JOB_USAGE.json')
    need(rec['module'] == module and rec['args'] == args and rec['fixture']
         and rec['host'] == 'W' and result['artificial'] and result['verified']
         and result['registered_panels'] == 0, 'Scope')
    need(all(record['human_fold'] is False and record['release'] is False
             for record in (final, result, rec)), 'Human or release route')
    need(worker['owner'] == launch['native'] == owner['native']
         and worker['threads'] == rec['threads'] == 1
         and worker['gpu'] is rec['gpu'] is False, 'Identity or profile')
    need(worker['review'] == launch['review'] == owner['review'] == final['review']
         and rec['at'] <= launch['at'] <= worker['at'] <= final['at'], 'Launch review')
    need(usage['exit_code'] == 0 and usage['includes_all_descendants_and_exited_processes']
         and usage['cpu_seconds'] > 0, 'Accounting')
    return result, dict(reviewed=rec['at'], start=launch['at'], stop=final['at'],
                        cpu_seconds=usage['cpu_seconds'], review=final['review'],
                        usage=final['usage'], result=final['result'], terminal=sha(d / 'BLOCK_DONE.json'))


def module_pins(*names):
    return {p.name: sha(p) for p in (runner.HERE / ('week20_' + n + '.py') for n in names)}


def transfer_check():
    previous = read(STAGE / 'TRANSFER_REHEARSAL.json')
    need(previous['modules'] == module_pins('transfer_rehearsal', 'atlas')
         and previous['design'] == sha(DESIGN / 'TRANSFER_REHEARSAL.md'), 'Transfer pins')
    attempts = {}
    fits = cells = checks = 0
    error = 0.
    layout = acoustic.FOLDS
    need(set(previous['rows']) == set(layout), 'Source list')
    for k in layout:
        tag = 'transfer-drill-' + k
        record, attempts[tag] = receipt(tag, 'transfer_rehearsal', [k])
        d = LOCAL / tag
        need(record['source'] == k and set(record['targets']) == set(layout)
             and record['targets'] == previous['rows'][k] and record['cells'] == 75
             and read(d / 'STEP.json')['completed'] == 75, 'Matrix')
        worst = 0.
        for t in layout:
            path = d / 'work' / (t + '.json')
            need(sha(path) == record['targets'][t], 'Direction digest')
            hashes = read(path)
            actors = transfer.artificial(t, 'a2' in (k, t))[2]
            if t == 'a2':
                actors = actors[actors % 2 == 1]
            folds = layout[k] if k == t else 1
            need(set(hashes) == set(map(str, range(6, 21))), 'Rank keys')
            for r in range(6, 21):
                path = d / 'work' / f'{t}-{r:02}.json'
                need(sha(path) == hashes[str(r)], 'Rank digest')
                v = read(path)
                need(v['rank'] == r and v['windows'] == len(actors) and v['speakers'] == len(set(actors))
                     and v['folds'] == folds and v['references'] == folds * 500
                     and v['endpoint'] == (r in (6, 20)) and 0 <= v['max_abs_error'] < 1.e-8,
                     'Rank record')
                worst = max(worst, v['max_abs_error'])
                fits += folds
                cells += 1
                checks += folds * v['endpoint']
        need(record['fits'] == 15 * (layout[k]+4) and record['endpoint_checks'] == 2 * (layout[k]+4)
             and record['matched_references'] == 500 * record['fits']
             and record['max_abs_error'] == worst, 'Transfer totals')
        error = max(error, worst)
    atlas, attempts['atlas-drill'] = receipt('atlas-drill', 'atlas', ['synthetic'])
    need(atlas == previous['atlas_fixture'] and atlas['layouts'] == 5 and atlas['roundtrips'] == 2705
         and atlas['ranks'] == 8 and read(LOCAL/'atlas-drill/STEP.json')['completed'] == 5, 'Atlas')
    need(attempts == previous['attempts'] and previous['rank_cells'] == cells == 375
         and previous['fold_fits'] == fits == 1185 and previous['directions'] == 25
         and previous['endpoint_checks'] == checks == 158 and previous['max_abs_error'] == error
         and previous['matched_references'] == 500 * fits and previous['human_fold'] is False
         and previous['release'] is False and previous['registered_panels'] == 0
         and sum(row['cpu_seconds'] for row in attempts.values()) == previous['worker_tree_cpu_seconds'],
         'Transfer receipt')
    return cells


def readout_check():
    attempts, rows = {}, {}
    for k, folds in acoustic.FOLDS.items():
        tag = 'readout-drill-' + k
        result, attempts[tag] = receipt(tag, 'acoustic_drill', [k])
        d = LOCAL / tag
        need(result['source'] == k and set(result['folds']) == set(map(str, range(folds)))
             and result['interval_draws'] == 4000 and read(d/'STEP.json')['completed'] == folds,
             'Source keys')
        (_, _, a, _), s = acoustic.construct(k)
        nf, nc = {'c3': (11, 1), 'c3b': (5, 5), 'crema': (5, 2),
                  'ravdess': (6, 2), 'a2': (2, 1)}[k]
        target = a % 2 == 1 if k == 'a2' else a >= 0
        refs = 1000 * folds * (1 if k == 'a2' else 2)
        need(result['contributors'] == len(set(a[target])) and result['held'] == target.sum()
             and result['references'] == refs and 0 <= result['max_abs_error'] < 1.e-8, 'Readout')
        for j in range(folds):
            path = d / 'work' / f'fold{j:02}.json'
            need(result['folds'][str(j)] == sha(path), 'Fold hash')
            v = read(path)
            held = target if k == 'a2' else (a % nf == j // nc) & (s % nc == j % nc)
            need(v['fold'] == j and v['observations'] == held.sum() and v['speakers'] == len(set(a[held]))
                 and v['clip_only'] == (k == 'a2') and 0 <= v['max_error'] <= result['max_abs_error'],
                 'Fold support')
        rows[k] = dict(folds=folds, references=refs, interval_draws=result['interval_draws'],
                       max_abs_error=result['max_abs_error'])
    totals = {name: sum(v[name] for v in rows.values()) for name in ('folds', 'references', 'interval_draws')}
    need(totals == dict(folds=59, references=117000, interval_draws=20000), 'Incomplete readout')
    return dict(id='OPS-W20-ACOUSTIC-READOUT', design=sha(DESIGN / 'ACOUSTIC_READOUT_TEST.md'),
                modules=module_pins('acoustic_reader', 'acoustic_drill'), attempts=attempts, rows=rows,
                totals=totals, max_abs_error=max(v['max_abs_error'] for v in rows.values()),
                worker_tree_cpu_seconds=sum(v['cpu_seconds'] for v in attempts.values()),
                hosts=['W'], threads_per_worker=1, gpu=False, release=False, registered_panels=0,
                human_fold=False, scope='Synthetic full layouts with fixed directions. Neither a tournament '
                'refit nor an independent human replay. No calibration or reserve credit.')


if __name__ == '__main__':
    print('Verified transfer cells', transfer_check())
    value = readout_check()
    stored = read(STAGE / 'ACOUSTIC_READOUT_TEST.json')
    need(stored == dict(value, at=stored['at']), 'Readout receipt')
    print('Verified synthetic readout', value['totals'])
