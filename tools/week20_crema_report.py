"""Render the CREMA-D calibration from the reviewed synthetic aggregate only."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = 'W20-DERIVE-1-crema-cal'
TABLE = ROOT / 'results/phase_2_4_stage_15/WEEK20/GEOMETRY02_CREMA_RECOUNT.json'
DIGEST = '1b5afa240a353d17fef425b33cf7b5f79d560280ad116794265af47f679af37f'
REPORT = ROOT / 'docs/exchange/r48' / (KEY + '.md')


def render():
    raw = TABLE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('CREMA-D table changed')
    bank = json.loads(raw)
    n, counts = bank['panels'], bank['counts']
    check, limit = bank['checks'], bank['thresholds']
    if not (bank['source'] == 'crema' and bank['kind'] == 'constructed'
            and bank['human_fold'] is bank['release'] is False
            and bank['people_scored'] == 0 and n == 200
            and bank['grid'] == [.15, .25, .40] and len(counts) == 8
            and all(type(c) is int and 0 <= c <= n for c in counts)
            and bank['checkpoints'] == 8 * n and check['mirrored_files'] == 8 * n + 4
            and check['readback_cpu_seconds'] > 0 and check['terminal']):
        raise ValueError('Incomplete synthetic evidence')
    smooth, shuffled, lo, mid, hi, a, b, c = counts
    leak = bank['leakage']
    if not (bank['eligible'] is True and max(smooth, shuffled) <= limit['per_null']
            and smooth + shuffled <= limit['combined_null'] and limit['nondecreasing']
            and lo <= mid <= hi and a <= b <= c and min(mid, b) >= limit['middle']
            and 0 <= leak < limit['leakage_below']):
        raise ValueError('Independent calibration decision disagrees')
    size = bank['layout']
    doses = ', '.join(f'{d:.2f}' for d in bank['grid'])
    parts = [
        'Could the detector recover planted directions in the CREMA-D speech layout '
        'while rejecting smooth and shuffled inputs? The [registration](../../design/stage-15/week20/GEOMETRY.md) '
        'predicted that recovery would hold steady or improve as the signal grew.',
        f"[CREMA-D]({bank['source_page']}/tree/{bank['source_revision']}) · "
        '[Source study](https://doi.org/10.1109/TAFFC.2014.2336244) · Class P · '
        '[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) and '
        '[DbCL 1.0](https://opendatacommons.org/licenses/dbcl/1-0/). '
        f"Spark B simulated a layout of {size['actors']} actors, {size['scripts']} scripts, "
        f"{size['clips']:,} clips and {size['windows']:,} windows. "
        'The calibration used only dimensions and the split design. It scored no people.',
        f'Each condition had {n} simulated panels. The detector fired on {smooth} smooth '
        f"and {shuffled} shuffled panels. The limits were {limit['per_null']} for each "
        f"and {limit['combined_null']} combined. At strengths {doses}, detections numbered "
        f'{lo}, {mid}, {hi} for sparse mixtures and {a}, {b}, {c} for single directions. '
        f"Both series had to reach {limit['middle']} at the middle strength and never decline. "
        f"The largest cosine measuring residual nuisance was {leak:g}, below {limit['leakage_below']:.2f}.",
        '**Calibration passed.** Both series met the registered recovery rule. '
        f"The workstation independently recounted all {bank['checkpoints']:,} checkpoints "
        f"after matching all {check['mirrored_files']:,} files to Spark B.",
        f'At the weakest strength the detector missed {n - lo} of {n} sparse mixtures. The counts describe '
        'the complete simulation bank. They provide no human estimate or confidence interval.',
        'This decision applies only to CREMA-D. Speaker estimates await the ordered '
        'reserves, independent replay and disclosure review. No change to ToMpathy follows.',
        '[Aggregate table](../../../results/phase_2_4_stage_15/WEEK20/GEOMETRY02_CREMA_RECOUNT.json) · '
        '[Independent recount](../../../runners/drive/cards/week20_readback.py) · '
        '[Report generator](../../../tools/week20_crema_report.py)',
    ]
    return f'# {KEY} • Synthetic calibration\n\n' + '\n\n'.join(
        f'{i}. {body}' for i, body in enumerate(parts, 1)) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    expected = render().encode('utf8')
    if args.write and not REPORT.exists():
        with REPORT.open('xb') as out:
            out.write(expected)
    if REPORT.read_bytes() != expected:
        raise ValueError('CREMA-D report drift')
    print(KEY, hashlib.sha256(expected).hexdigest())


if __name__ == '__main__':
    main()
