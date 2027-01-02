"""Produce the Week 20 RAVDESS instrument report from a reviewed synthetic table."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / 'results/phase_2_4_stage_15/WEEK20/GEOMETRY02_RAVDESS_RECOUNT.json'
SHA = '7fbb1d8c714359f849ec0df4a80b18e2b289660c20c4ac070f2acef91f766cfb'
KEY = 'W20-DERIVE-1-ravdess-cal'
REPORT = ROOT / 'docs/exchange/r48' / (KEY + '.md')


def render():
    raw = TABLE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError('Changed RAVDESS recount')
    bank = json.loads(raw)
    n = bank['panels']
    counts = bank['counts']
    if not (bank['source'] == 'ravdess' and bank['kind'] == 'constructed'
            and bank['human_fold'] is bank['release'] is False
            and bank['people_scored'] == 0 and n == 200
            and bank['checkpoints'] == 8 * n
            and bank['checks']['mirrored_files'] == 8 * n + 4
            and bank['checks']['result'] and bank['checks']['readback_cpu_seconds'] > 0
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
        '[RAVDESS speech archive, release 1.0.0](https://zenodo.org/records/1188976) · '
        '[Original validation study](https://doi.org/10.1371/journal.pone.0196391) · '
        '[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). '
        'Class P. The speech recordings stayed on the workstation. Spark B received only '
        'the dimensions and split design for these simulations. The simulations used '
        'neither song recordings nor human ratings.',
        f'Each condition had {n} artificial panels. The smooth and shuffled nulls gave '
        f'{smooth} and {shuffled} detections. At doses {grid}, sparse mixtures gave '
        f'{lo}, {mid}, {hi} detections and single directions gave {a}, {b}, {c}. '
        f'The maximum residual nuisance cosine was {leak:g}. Each null permits at most '
        '10 detections and both together permit at most 18. Both series must reach '
        '185 at the middle dose and never decline. The cosine must be below 0.10.',
        '**Calibration passed.** The independent workstation count matched the Spark B '
        'decision across all eight conditions.',
        'The counts cover all simulated panels. They give no estimate or '
        'confidence interval for human voices. The planted directions have no emotion labels.',
        'The instrument qualified for the RAVDESS comparison only. Speaker results require '
        'contributor checks, ordered reserve tiers, independent replay and release review. '
        'The five protected family positions remain fixed.',
        '[Verified table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_RAVDESS_RECOUNT.json) · '
        '[Independent recount](../../../runners/drive/cards/week20_readback.py) · '
        '[Report generator](../../../tools/week20_ravdess_report.py)',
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
        raise ValueError('RAVDESS report drift')
    print(KEY, hashlib.sha256(expected).hexdigest())


if __name__ == '__main__':
    main()
