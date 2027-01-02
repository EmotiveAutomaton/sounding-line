"""Render the two A2 dispositions from the completed synthetic recount only."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'docs/exchange/r48'
TABLE = ROOT / 'results/phase_2_4_stage_15/WEEK20/GEOMETRY02_A2_RECOUNT.json'
PIN = '1171a3b04a2787f25805ee54e0612aba917d761fea2e7a65d225e4ec025387ce'
ARM = 'W20-DERIVE-1-a2'
CAL = ARM + '-cal'


def render():
    raw = TABLE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError('Changed independent recount')
    t = json.loads(raw)
    n, counts = t['panels'], t['counts']
    if not (t['source'] == 'a2' and n == 200 and len(counts) == 8
            and all(type(x) is int and 0 <= x <= n for x in counts)
            and t['grid'] == [.15, .25, .40] and t['checkpoints'] == 8*n
            and t['checks']['mirrored_files'] == 8*n + 4 and t['people_scored'] == 0
            and t['human_fold'] is t['release'] is t['eligible'] is False):
        raise ValueError('Wrong evidence scope')
    x, y, low, mid, high, a, b, c = counts
    if not (x <= 10 and y <= 10 and x+y <= 18 and 0 <= t['leakage'] < .10
            and low <= mid and mid >= 185 and a <= b <= c and b >= 185
            and high < mid and mid-high == t['sparse_middle_only'] - t['sparse_high_only']):
        raise ValueError('Unexpected control decision')
    rule = ('Both nulls must remain at or below 10 calls, with at most 18 together. '
            'Each plant must reach 185 calls at the middle dose and never decline. '
            'The residual nuisance cosine must be below 0.10.')
    doses = ', '.join(format(d, '.2f') for d in t['grid'])
    summary = (f'Across {n} constructed panels per condition the nulls gave {x} and {y} calls. '
               f'At doses {doses}, sparse mixtures gave {low}, {mid}, {high} calls and '
               f'single directions gave {a}, {b}, {c}. The nuisance cosine was {t["leakage"]:g}.')
    reason = (f'Sparse recovery fell from {mid} to {high} at the last step. '
              'Both nulls, both middle doses and the nuisance check passed.')
    terms = ('[EmoGator contributors and original study](https://github.com/fredbuhl/EmoGator), '
             'v2 clip projection, Class P, Apache 2.0. The local projection stayed on the workstation. '
             'The simulation used dimensions only. Zero people were scored.')
    links = ('[Verified table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_A2_RECOUNT.json) · '
             '[Independent recount](../../../runners/drive/cards/week20_readback.py) · '
             '[Report generator](../../../tools/week20_a2_report.py)')
    sections = {
        CAL: ('Synthetic calibration', [
            'Can the detector recover both kinds of planted directions without mistaking smooth or shuffled signals for structure? '
            'The [registered test](../../design/stage-15/week20/GEOMETRY.md) predicted ordered recovery for both.',
            terms,
            summary + ' ' + rule,
            '**Calibration held.** ' + reason,
            'These are complete simulation counts. There is no human effect or confidence interval. A single feature vector per clip cannot establish a within-clip change.',
            'The [human comparison](W20-DERIVE-1-a2.md) stays withheld. The original monotonicity rule remains binding. A changed instrument would need separate registration and independent calibration.',
            links]),
        ARM: ('Evaluation withheld', [
            'Do stable directions and depleted midpoints generalize to unseen speakers? The [prediction](../../design/stage-15/week20/VOICE_READOUT.md) required both on the held parity group.',
            terms,
            'No human likelihood gain, ray stability, midpoint deficit, named-pair estimate, interval or probability was computed. ' + reason,
            '**Withheld.** The [required calibration](W20-DERIVE-1-a2-cal.md) did not qualify. No A2 primary, deeper continuation or dependent transfer can proceed.',
            'This says nothing about the presence or absence of structure in human voices. The other sources retain independent decisions.',
            'Only a separately reviewed instrument with passing controls and contributor checks could support a new evaluation. Keep the original comparison closed and the five family positions intact.',
            links])}
    return {key: f'# {key} • {heading}\n\n' + '\n\n'.join(
        f'{i}. {body}' for i, body in enumerate(parts, 1)) + '\n'
        for key, (heading, parts) in sections.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for key, text in render().items():
        path = FOLDER / (key+'.md')
        expected = text.encode('utf-8')
        if args.write and not path.exists():
            with path.open('xb') as out:
                out.write(expected)
        if path.read_bytes() != expected:
            raise ValueError('Report drift ' + key)
        print(key, hashlib.sha256(expected).hexdigest())


if __name__ == '__main__':
    main()
