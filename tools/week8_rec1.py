"""Replay the November 28 editorial checks from released records."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = '1d9925e62d99ed01c4961d8070ffd915bce1d11e'
WEEK = ROOT / 'results/phase_2_4_stage_15/WEEK8'
TABLE = 'docs/exchange/r48/MNG1.csv'


def read_rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def audit():
    intake = json.loads((ROOT / 'docs/design/stage-15/week8/INTAKE_2026-11-28.json').read_bytes())
    packet = ROOT / 'docs/design/stage-15/week8/PACKET.md'
    if hashlib.sha256(packet.read_bytes()).hexdigest() != intake['original_packet_sha256']:
        raise ValueError('Original packet pin differs')
    original = subprocess.check_output(['git', 'show', BASE + ':' + TABLE], cwd=ROOT)
    before = read_rows(original.decode('utf8'))
    after = read_rows((ROOT / TABLE).read_text(encoding='utf8'))
    years = ('2010', '2012', '2013', '2021')
    labels = {y + ', ' + old: y + ', ' + new for y in years for old, new in (
        ('matched', 'episodes joined'), ('eligible', 'episodes with valid rating and weight'))}
    changes = []
    for row in before:
        if row['quantity'] in labels:
            changes.append(row['quantity'])
            row['quantity'] = labels[row['quantity']]
    if sorted(changes) != sorted(labels) or before != after:
        raise ValueError('Episode counts, intervals or unaffected table rows differ')
    counts = {r['quantity']: r['estimate'] for r in after}
    for year in years:
        if int(counts[year + ', episodes joined']) < int(counts[year + ', episodes with valid rating and weight']):
            raise ValueError('Valid episodes exceed joined episodes')
    claims = (WEEK.parent / 'CLAIMS.md').read_text(encoding='utf8').splitlines()
    historical = ('SLD5', 'SLD7', 'ADP1')
    for card in historical:
        if not any('| S15-W8-' + card + '-' in line and 'superseded by R50' in line for line in claims):
            raise ValueError('Missing prior set-point interpretation for ' + card)
    ledger = json.loads((WEEK.parent / 'CLAIM_LEDGER.json').read_bytes())
    records = {row['id']: row for row in ledger['rows']}
    if records['OPS-S15-W8-TMP2-DN-SOURCE-REHEARSAL']['theory_tags'] != ['R38-S1']:
        raise ValueError('Incorrect TMP2 rehearsal tag')
    if records['OPS-S15-W8-LGH7-MEETING-ROLES']['outcome'] != 'class P result':
        raise ValueError('AMI role comparison lacks its public classification')
    if not any('question' in v for v in records['S15-W8-RML1-R48']['theory_tags']):
        raise ValueError('Missing PLAY question attribution')
    if 'anxiety flag was constant in both diaries' not in (ROOT / 'docs/exchange/r48/DRV1.md').read_text(encoding='utf8'):
        raise ValueError('DRV1 constant-flag limit missing')
    return {'labels_corrected': len(changes), 'years_checked': len(years), 'prior_set_point_studies': len(historical),
            'all_mng1_table_rows_replayed': len(after), 'packet_sha256': intake['original_packet_sha256']}


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True))
