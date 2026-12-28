"""Build the Week 17 R2 inventory from reconciled, whole-source aggregates on W."""
import csv
import io
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import filehash, read
from runners.drive.cards.week15 import require
from tools import r48_reports as rr, week17_index
from tools.week11_reports import save

KEY = 'W17-R2-FULL-CHESS-AND-SPEECH-SWEEP'
STAGE = ROOT / 'results/phase_2_4_stage_15'
RAW = STAGE / 'raw/drive-week17-20261223'
LOCAL = ROOT / '.agent-state/drive-20261223/week17'
TERMINAL = '5d44faedb5ffbbc7c112c57054faee0e78870854da50a54c9347c540f846890b'
PROOF = '552b3896024078f2da267d3dcac9d89f0729d56d9e1b6a66c7653f081e0a2115'
BANDS = ('bullet', 'blitz', 'rapid', 'classical', 'unknown')


def checked():
    """Recheck the pinned joint receipt before reducing any source figures."""
    from tools import week17_r2_audit as audit
    path = RAW / KEY
    require(filehash(path / 'COMPLETE.json') == TERMINAL and
            filehash(path / 'cell-proof.json') == PROOF, 'Changed joint review')
    terminal = read(path / 'COMPLETE.json')
    audit.verify_charge(path, terminal)
    require(filehash(path / 'CHECKS.json') == terminal['checks_sha256'] and
            filehash(path / 'RESULT.json') == terminal['result_sha256'] and
            read(path / 'CHECKS.json')['files'] == {'cell-proof.json': PROOF},
            'Changed proof inventory')
    data = read(path / 'cell-proof.json')['data']
    require(data['terminals'] == {u: filehash(RAW / u / 'COMPLETE.json')
                                  for u in [audit.CHESS, *audit.ICSI, *audit.SPEECH]} and
            data['blocks'] == {k: filehash(LOCAL / 'blocks' / k / 'BLOCK_DONE.json')
                               for k in audit.BLOCKS}, 'Changed source jobs')
    require(audit.audit() == data['review']['audit'], 'Changed component audit')
    require(data['review']['naturalistic'] ==
            dict(assigned_pairs=46810, finished=5, verified_chunks=735), 'Pair inventory')
    require(data['review']['meetings']['types'] ==
            dict(turn=333, unresolved=135, unassigned=156), 'Meeting inventory')
    for unit, h in data['terminals'].items():
        rec = read(LOCAL / 'inspections' / ('r2-component-' + h + '.json'))
        require(rec['completed_sha256'] == h and rec['unit'] == unit,
                'Missing component inspection')
    census = read(RAW / audit.CHESS / 'cell-census.json')['data']
    meeting = Counter()
    paired = Counter()
    for u in sorted(audit.ICSI):
        meeting.update(read(RAW / u / 'RESULT.json')['coverage'])
    for u in sorted(audit.SPEECH):
        paired.update(read(RAW / u / 'RESULT.json')['summary'])
    return census, meeting, paired


def value(label, estimate, size, unit, kind='support'):
    require(size > 0 and math.isfinite(estimate), 'Empty or invalid measurement')
    return dict(quantity=label, estimate=estimate, lower='', upper='', size=size,
                unit=unit, observations='', reading=kind)


def census_rows(c):
    months = c['months']
    total = sum(m['games'] for m in months)
    repeats = c['repeats']['all']
    require(len(months) == 2 and 0 <= c['both_months'] <= repeats <= c['unique'] and
            sum(c['appearances'].values()) + c['unique'] - repeats
            + sum(m['unidentified_sides'] for m in months) == 2 * total, 'Side accounting')
    yield value('Accounts playing at least twice', repeats, c['unique'], 'accounts')
    yield value('Repeat accounts active in both months', c['both_months'], repeats, 'repeat accounts')
    yield value('Games read across May and June', total, 2, 'months')
    yield value('Distinct accounts', c['unique'], total * 2, 'player slots')
    for month, m in zip(('May', 'June'), months):
        require(sum(m['bands'].values()) == m['games'], 'Unknown time control')
        yield value(month + ' games', m['games'], total, 'games')
        yield value(month + ' unidentified appearances', m['unidentified_sides'], m['games'] * 2, 'player slots')
        for band in BANDS:
            yield value(month + ' games, ' + band, m['bands'][band], m['games'], 'games')
    for band in BANDS:
        require(0 <= c['within_band'][band] <= c['repeats'][band] <= repeats, 'Band accounting')
        yield value(band.title() + ' at least once among repeat accounts',
                    c['repeats'][band], repeats, 'repeat accounts')
        yield value(band.title() + ' at least twice', c['within_band'][band], repeats, 'repeat accounts')
        yield value(band.title() + ' appearances by repeat accounts', c['appearances'][band],
                    sum(m['bands'][band] for m in months) * 2, 'player slots')


def sound_rows(group, c):
    n, active, triples = c['signals'], c['active'], c['triples']
    require(c['candidate'] >= active >= triples > 0 and
            c['spans'] >= c['active_spans'] >= 0, 'Frame accounting')
    for key, label in [('spans', 'source intervals'), ('active_spans', 'intervals with active frames'),
                       ('candidate', 'candidate frames'), ('active', 'active frames'),
                       ('triples', 'frames with three accepted poles')]:
        yield value(group + ' · ' + label, c[key], n, 'channels')
    for i in (1, 2, 3):
        yield value(f'{group} · mean F{i} in Hz', c[f'f{i}_sum'] / triples,
                    triples, 'accepted frames', 'descriptive')
    yield value(group + ' · mean negative slope in dB/octave', c['warmth_sum'] / active,
                active, 'active frames', 'descriptive')
    for i in range(1, 5):
        count = c[f'detail{i}_n']
        ss = c[f'detail{i}_ss']
        require(count > 0 and ss >= 0, 'Missing detail level')
        yield value(f'{group} · level {i} total detail energy in dB²', ss, count,
                    'coefficients', 'descriptive')


def tables(c, meeting, paired):
    rows = list(census_rows(c))
    rows.append(value('ICSI meetings with linked turns', 54, 75, 'meetings'))
    for code, group, n in [('turn', 'ICSI linked turns', 333),
                           ('unresolved', 'ICSI unresolved tracks', 135),
                           ('unassigned', 'ICSI unassigned tracks', 156)]:
        tag = code + '_'
        sub = Counter({k[len(tag):]: v for k, v in meeting.items() if k.startswith(tag)})
        require(sub['signals'] == n, 'Channel partitions')
        rows.append(value(group + ' · channels', n, 624, 'channels'))
        rows.extend(sound_rows(group, sub))
    require(paired['sides'] == 93620 == paired['signals'] +
            2 * (paired['unsupported_pairs'] + paired['clock_excluded']), 'Pair support')
    for key, label in [('signals', 'channels with supported pairs'), ('empty', 'empty channels'),
                       ('no_activity', 'channels without activity labels')]:
        rows.append(value('Seamless · ' + label, paired[key], 93620, 'channels'))
    for key, label in [('unsupported_pairs', 'pairs without usable turns or support'),
                       ('clock_excluded', 'pairs excluded for incompatible clocks')]:
        rows.append(value('Seamless · ' + label, paired[key], 46810, 'pairs'))
    rows.extend(sound_rows('Seamless paired turns', paired))
    require(len({r['quantity'] for r in rows}) == len(rows), 'Duplicate row')
    return rows

def build():
    c, meeting, paired = checked()
    rows = tables(c, meeting, paired)
    table = rr.OUT / (KEY + '.csv')
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rr.FIELDS, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    released = out.getvalue().encode('utf8')
    require(not table.exists() or table.read_bytes() == released, 'Changed release')
    if not table.exists():
        table.write_bytes(released)
    dest = STAGE / 'WEEK17' / (KEY[4:] + '.json')
    terminal = read(RAW / KEY / 'COMPLETE.json')
    review = read(RAW / KEY / 'cell-proof.json')['data']['review']
    charges = [read(f)['cpu_seconds'] for f in (LOCAL / 'overhead').glob('17984*.json')
               if read(f)['kind'] == 'R2 review and admission']
    require(len(charges) == 6 and sum(charges) == 2472.703125, 'R2 overhead drift')
    record = dict(scope='support', completed=terminal['at'], review=terminal['review'],
                  terminal_sha256=TERMINAL, checks_sha256=terminal['checks_sha256'],
                  proof_sha256=PROOF, table_sha256=filehash(table), released_rows=len(rows),
                  jobs=review['audit']['jobs'], blocks=review['audit']['blocks'],
                  component_cpu_seconds=review['audit']['child_cpu_seconds'],
                  review_and_admission_cpu_seconds=sum(charges),
                  joint_cpu_seconds=read(RAW / KEY / 'COST.json')['cpu_seconds'],
                  shared_supervision='Charged separately by the R2 and R3 controller.',
                  original_gates_unchanged=True)
    require(not dest.exists() or read(dest) == record, 'Changed receipt')
    save(dest, record)
    q = 'How much of the chess and speech archives supports the registered measurements?'
    spec = dict(
        week=17, question=q, short=q, record=dest.relative_to(ROOT).as_posix(),
        prediction=('Two independent game header readers should agree exactly. Every microphone and '
                    'recording pair should be accounted for once, including unusable signals.'),
        source=('Lichess rated standard games for May and June 2017 (CC0), ICSI Meeting Corpus '
                'close-talk audio (CC BY 4.0) and Meta Seamless Interaction naturalistic audio '
                'and activity labels (CC BY-NC 4.0, noncommercial research).'),
        sample=('The two chess archives contain 23,206,519 games. The speech inventory comprises 624 '
                'channels in 75 meetings and 46,810 two-sided recordings. Accounts, channels and '
                'recordings can recur. The inventories do not identify a count of distinct people.'),
        method=('We counted accounts with two appearances or more across the two months. '
                'Time bands use initial seconds plus 40 increments, with boundaries at 180, 480 '
                'and 1,500 seconds. Accounts can appear in multiple bands. Only linked ICSI tracks '
                'support turn attribution. We excluded redactions and used separate recording '
                'diagnostics for the other channels. We removed competing speech from linked '
                'turns. We measured 40 ms frames every 10 ms at 8 kHz. F1 to F3 are means over frames '
                'with three accepted order-10 linear prediction poles. The slope uses 200 to 3,500 Hz. '
                'Each Haar energy sums squared detail coefficients of log power over uninterrupted runs. '
                'These are finite archive totals and frame summaries. No sampling interval, null band '
                'or directional outcome test was registered for them.'),
        verdict='coverage verified',
        basis=(f"Both readers found {c['repeats']['all']:,} repeat accounts. "
               f"Of those, {c['both_months']:,} appeared in both months. "
               f"Only 333 channels in 54 meetings supported linked turns. "
               f"Of 46,810 pairs, {paired['signals']//2:,} supported signal processing."),
        limit=('Missing game end times prevent identifying a ten-minute stop. Repeated recordings '
               'and overlapping frames preclude treating these counts as independent observations. '
               'The second speech pass verified the inventory and sums without refitting the waveforms.'),
        headline=rows[0]['quantity'], status='Aggregate inventory in full',
        withheld=('No registered aggregate is withheld. Source rows, keys, speech and individual '
                  'profiles stay local under R48. A stopping analysis requires verified end times '
                  'and a qualified control. No game outcomes were read.'),
        **{'class': 'P'})
    specs = read(rr.SPECS)
    require(KEY not in specs or specs[KEY] == spec, 'Existing report differs')
    specs[KEY] = spec
    save(rr.SPECS, specs)
    rr.build()
    rr.build(check=True)
    week17_index.build()
    print(len(rows), 'aggregate quantities')


if __name__ == '__main__':
    build()
