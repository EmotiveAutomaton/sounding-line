"""Produce the Week 20 VIVAE instrument report from a reviewed synthetic table."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'results/phase_2_4_stage_15/WEEK20/GEOMETRY02_C3_RECOUNT.json'
SHA = '197a31849a41c28fc70387eaa7a0fbd28a0c255b46a39a814a538de1421ac740'
KEY = 'W20-DERIVE-1-c3-cal'
REPORT = ROOT / 'docs/exchange/r48' / (KEY + '.md')


def render():
    raw = TABLE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Changed C3 recount')
    bank = json.loads(raw)
    n = bank['panels']
    counts = bank['counts']
    if not (bank['source'] == 'c3' and bank['kind'] == 'constructed'
            and bank['human_fold'] is bank['release'] is False
            and bank['people_scored'] == 0 and n == 200
            and bank['checkpoints'] == 8 * n
            and bank['checks']['mirrored_files'] == 8 * n + 4
            and bank['grid'] == [.15, .25, .40] and len(counts) == 8
            and all(type(q) is int and 0 <= q <= n for q in counts)):
        raise ValueError('Scope or coverage error')
    smooth, shuffled, lo, mid, hi, a, b, c = counts
    leak = bank['leakage']
    if not (max(smooth, shuffled) <= 10 and smooth + shuffled <= 18
            and lo <= mid <= hi and a <= b <= c and min(mid, b) >= 185
            and 0 <= leak < .10 and bank['eligible'] is True):
        raise ValueError('The control decision does not match the reviewed table')
    grid = ', '.join(format(d, '.2f') for d in bank['grid'])
    sections = [
        'Can the detector recover both kinds of planted directions while rejecting smooth '
        'and shuffled inputs? The [registered test](../../design/stage-15/week20/GEOMETRY.md) '
        'predicted nondecreasing recovery with increasing signal strength.',
        '[VIVAE, Zenodo 4066235](https://zenodo.org/records/4066235) · '
        '[Original corpus study](https://doi.org/10.1037/emo0001048) · '
        '[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). '
        'Class P. The local noncommercial projection preserves the samples and uses '
        'deidentified filenames and an index. Only dimensions entered these simulations. '
        'No recordings or participant records were sent to Spark B.',
        f'Each condition had {n} artificial panels. The smooth and shuffled nulls gave '
        f'{smooth} and {shuffled} detections. At doses {grid}, sparse mixtures gave '
        f'{lo}, {mid}, {hi} detections and single directions gave {a}, {b}, {c}. '
        f'The maximum residual nuisance cosine was {leak:g}. Each null permits at most '
        '10 detections and both together permit at most 18. Both series must reach '
        '185 at the middle dose and never decline. The cosine must be below 0.10.',
        '**Calibration passed.** The independent workstation count matched the Spark B '
        'decision across all eight conditions.',
        'These counts describe the complete simulation bank. They give no estimate or '
        'confidence interval for human voices. The planted directions have no emotion labels.',
        'This qualifies only the C3 instrument. The speaker comparison requires its own '
        'contributor checks, ordered reserve tiers, independent replay and release review. '
        'The five protected family positions remain fixed.',
        '[Verified table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_C3_RECOUNT.json) · '
        '[Independent recount](../../../runners/drive/cards/week20_readback.py) · '
        '[Report generator](../../../tools/week20_c3_report.py)',
    ]
    return f'# {KEY} • Synthetic calibration\n\n' + '\n\n'.join(
        f'{i}. {body}' for i, body in enumerate(sections, 1)) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    expected = render().encode('utf8')
    if args.write and not REPORT.exists():
        with REPORT.open('xb') as out:
            out.write(expected)
    if REPORT.read_bytes() != expected:
        raise ValueError('C3 report drift')
    print(KEY, hashlib.sha256(expected).hexdigest())


if __name__ == '__main__':
    main()
