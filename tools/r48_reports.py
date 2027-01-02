"""Build public reports from reviewed aggregate tables and verify publication bytes."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCHANGE = ROOT / 'docs/exchange'
OUT = EXCHANGE / 'r48'
INVENTORY = EXCHANGE / 'HELD_RESULTS_INVENTORY.md'
DIGEST = EXCHANGE / 'HELD_RESULTS_DIGEST.md'
SPECS = OUT / 'studies.json'
FIELDS = ['quantity', 'estimate', 'lower', 'upper', 'size', 'unit', 'observations', 'reading']
READINGS = {'positive', 'negative', 'descriptive', 'control', 'support'}
SEALED = OUT / 'sealed_tables.json'


def rows_for(key, spec, locks):
    path = OUT / (key + '.csv')
    data = path.read_bytes()
    reader = csv.DictReader(io.StringIO(data.decode('utf-8')))
    if reader.fieldnames != FIELDS:
        raise ValueError(f'{key}: unexpected aggregate schema')
    rows = list(reader)
    if spec['class'] == 'S':
        # Each digest identifies the checked projection of an original gate release.
        # Empty status-only tables contain no inferred estimates or participant counts.
        if hashlib.sha256(data).hexdigest() != locks[key]:
            raise ValueError(f'{key}: class S table differs from reviewed gate projection')
    for r in rows:
        if None in r or any(v is None for v in r.values()):
            raise ValueError(f'{key}: malformed row')
        if r['reading'] not in READINGS or not r['quantity'] or '|' in r['quantity']:
            raise ValueError(f'{key}: invalid row label')
        if spec['class'] == 'S':
            if (r['unit'] != 'people' or not r['size'].isdigit() or int(r['size']) < 11
                    or re.search(r'\b(minimum|maximum|min|max|id|pid|speaker key|participant key)\b', r['quantity'], re.I)):
                raise ValueError(f'{key}: invalid class S cell')
        for name in ['estimate','lower','upper','size','observations']:
            if r[name] and not math.isfinite(float(r[name])):
                raise ValueError(f'{key}: nonfinite value')
        if bool(r['lower']) != bool(r['upper']) or (r['lower'] and float(r['lower']) > float(r['upper'])):
            raise ValueError(f'{key}: invalid interval')
    return rows


def number(value):
    return format(float(value), '.6g') if value else '—'


def effect(r):
    result = number(r['estimate']) if r['estimate'] else '—'
    if r['lower']:
        result += f" [{number(r['lower'])}, {number(r['upper'])}]"
    return result


def relation(r):
    if r['reading'] in {'descriptive','control','support'}:
        return r['reading'].capitalize()
    if not r['lower']:
        return 'Interval unavailable'
    lo, hi = map(float, (r['lower'], r['upper']))
    if lo <= 0 <= hi:
        return 'Interval includes zero'
    return 'Predicted direction' if (lo > 0) == (r['reading'] == 'positive') else 'Opposite direction'


def render(key, s, rows):
    source_link = os.path.relpath(ROOT / s['record'], OUT).replace(os.sep, '/')
    lines = [f"# {key} · {s['question']}", '', f"**Registered prediction.** {s['prediction']}", '',
             f"**Source and sample.** Class {s['class']}. {s['source']} {s['sample']}", '',
             '**Registered quantities.** ' + s['method'], '']
    if rows:
        folded = len(rows) > 30
        if folded:
            first = next((r for r in rows if r['quantity'] == s.get('headline')), rows[0])
            lines += [f"{first['quantity']}: {effect(first)} ({first['size']} {first['unit']}).",
                      '', f'<details><summary>All {len(rows)} released quantities</summary>', '']
        lines += ['| Quantity | Estimate [interval] | Size and unit | Observations | Reading |',
                  '|---|---:|---|---:|---|']
        for r in rows:
            lines.append(f"| {r['quantity']} | {effect(r)} | {r['size']} {r['unit']} | {r['observations'] or '—'} | {relation(r)} |")
        if folded:
            lines += ['', '</details>']
    else:
        lines.append('The job returned no numerical rows. Estimate, interval and analytical sample size are unavailable.')
    lines += ['', f"**Verdict — {s['verdict']}.** {s['basis']}", '', '**Limit.** ' + s['limit'], '',
              '**Withholding and release condition.** ' + s['withheld'], '',
              f"[Released table]({key}.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record]({source_link})"]
    if s['class'] == 'S':
        lines[-1] += ' · [Retained reporting terms and source credits](../../design/stage-15/R48_SOURCE_TERMS.md)'
    return '\n'.join(lines) + '\n'


def inventory_ids():
    return [line.split('|')[1].strip() for line in INVENTORY.read_text(encoding='utf8').splitlines()
            if re.match(r'^\| [^|]+ \| [0-9]+ \| [PS] \|', line)]


def week19_digest():
    """Index separately generated Week 19 reports without changing the earlier register."""
    folder = ROOT / 'results/phase_2_4_stage_15/WEEK19'
    receipt = folder / 'QUEUE_CLOSE.json'
    if not receipt.is_file():
        return []
    close = json.loads(receipt.read_bytes())
    reports, tables = close['reports'], close['tables']
    # The last report covers the preceding reports. The closing receipt also pins
    # the verification inventory itself, in addition to its 17 source tables.
    final = 'W19-R4-GPT-EXTENSIONS-AND-R49-OPENERS.md'
    if not (close['local_dispositions'] == close['roster'] == 40 and
            len(reports) == 25 and final in reports and len(tables) == 18 and
            tables.get('PARITY.json') == close['parity']):
        raise ValueError('Incomplete Week 19 closure')
    for root, files, pattern in [(OUT, reports, r'W19-[a-zA-Z0-9-]+\.md'),
                                 (folder, tables, r'[A-Z0-9_-]+\.json')]:
        for name, checksum in files.items():
            if not re.fullmatch(pattern, name) or hashlib.sha256((root / name).read_bytes()).hexdigest() != checksum:
                raise ValueError(f'Week 19 receipt mismatch for {name}')
    parity = json.loads((folder / 'PARITY.json').read_bytes())
    if (len(set(parity['units'])) != 40 or
            parity['reports'] != {k: v for k, v in reports.items() if k != final} or
            parity['tables'] != {k: v for k, v in tables.items() if k != 'PARITY.json'}):
        raise ValueError('Week 19 inventories disagree')
    index = json.loads((ROOT / 'docs/design/stage-15/week19/REPORT_INDEX.json').read_bytes())
    if set(index) != set(reports):
        raise ValueError('Week 19 index differs from the verified reports')

    def headline(label, row, unit, fmt):
        if row['n'] < 11 or not row['lower'] <= row['upper']:
            raise ValueError('Invalid Week 19 headline')
        return (f"{label} {row['estimate']:{fmt}} [{row['lower']:{fmt}}, "
                f"{row['upper']:{fmt}}], {row['n']:,} {unit}")

    pace = json.loads((folder / 'SPILL_PACE.json').read_bytes())
    wash = json.loads((folder / 'WASH_INTERACTIONS.json').read_bytes())
    direct = json.loads((folder / 'WASH_DIRECT.json').read_bytes())
    estimates = {
        'W19-SPILL-1-pace.md': headline('Early pace (SD)', pace['verified']['early'], 'accounts', '+.8g'),
        'W19-WASH-1.md': ' · '.join(headline(k, wash[k.lower()]['summary'], 'people', '+.6f')
                                    for k in ('C1', 'Urai')),
        'W19-WASH-1-direct.md': headline('C1 baseline pupil', direct['c1']['verified']['tonic'], 'people', '.7g'),
    }
    lines = ['', '## Week 19 · Reports and control decisions', '',
             'The [return](WEEK19_RETURN.md) covers 40 entries. The '
             '[closing receipt](../../results/phase_2_4_stage_15/WEEK19/QUEUE_CLOSE.json) '
             'binds 25 reports, 17 supporting records and their verification index. '
             'Intervals are 95%. A dash means no human estimate is reported in that row.', '',
             '| Report | Week | Question | Release | Headline [interval] and size | Decision and limit |',
             '|---|---:|---|---|---|---|']
    for name, item in sorted(index.items()):
        if len(item['question'].split()) > 15 or any('|' in s or '\n' in s for s in item.values()):
            raise ValueError(f'Invalid digest row for {name}')
        if (name in estimates) != item['release'].endswith('summary'):
            raise ValueError(f'Inconsistent Week 19 release for {name}')
        lines.append(f"| [{name[:-3]}](r48/{name}) | 19 | {item['question']} | {item['release']} "
                     f"| {estimates.get(name, '—')} | {item['limit']} |")
    return lines


def checked_sections(key, data, base):
    """Recreate a numbered Week 21 report from checked aggregate cells only."""
    packet = data['aggregate']
    loc = packet['receipt']
    if not re.fullmatch(r'[A-Z0-9_-]+\.json', loc):
        raise ValueError('Bad receipt name ' + key)
    table = OUT / (key + '.csv')
    seal = base / loc
    if (hashlib.sha256(table.read_bytes()).hexdigest() != packet['table'] or
            hashlib.sha256(seal.read_bytes()).hexdigest() != packet['pin']):
        raise ValueError('Changed checked quantities ' + key)
    proof = json.loads(seal.read_bytes())
    if (proof['unit'] != key or proof['class'] != 'P' or proof['table'] != packet['table']
            or not proof['agreement'] or not proof['maximum_difference'] < 1e-8
            or proof['minimum_atom'] < 11 or len(packet['parts']) != 7):
        raise ValueError('Missing independent check or disclosure proof ' + key)
    quantities = rows_for(key, {'class': 'P'}, {})
    if not quantities or any(int(row['size']) < 11 or row['unit'] != 'people' for row in quantities):
        raise ValueError('Unsafe or empty aggregate ' + key)
    items = [f"{row['quantity']} {effect(row)} ({row['size']} people, {row['observations']} observations)"
             for row in quantities]
    return [piece.format(quantities='. '.join(items), check=format(proof['maximum_difference'], '.3g'))
            for piece in packet['parts']]


def preflight_digest(week):
    """Include reviewed local dispositions without treating them as publications."""
    base = ROOT / f'results/phase_2_4_stage_15/WEEK{week}'
    index = base / 'PREFLIGHT_REPORTS.json'
    if not index.exists():
        return []
    rows = json.loads(index.read_text(encoding='utf8'))
    roster = json.loads((base / 'ROW_STATUS.json').read_text(encoding='utf8'))
    summary = ['', f'## Week {week} • Source and instrument decisions', '',
               ('The reports distinguish independently checked behavioral estimates from synthetic control counts.' if week in (21, 22)
                else 'Counts refer to constructed panels per world. Human estimates require separate checks.'), '',
               '| Study | Question | Disposition | Evidence | Limit |',
               '|---|---|---|---|---|']
    for key, data in sorted(rows.items()):
        if not re.fullmatch(rf'W{week}-[a-zA-Z0-9-]+', key) or roster['positions'][key][0] not in ('local', 'closed'):
            raise ValueError('Unresolved or unregistered decision ' + key)
        p = OUT / (key + '.md')
        if hashlib.sha256(p.read_bytes()).hexdigest() != data['source']:
            raise ValueError(f'Week {week} evidence changed ' + key)
        lines = p.read_text(encoding='utf8').splitlines()
        if not all(any(re.match(r'^(?:## )?' + str(i) + r'\. ', s) for s in lines) for i in range(1, 8)):
            raise ValueError('Missing report section ' + key)
        if 'released_sha256' in data:
            if week != 22 or hashlib.sha256((base/'RELEASED.json').read_bytes()).hexdigest() != data['released_sha256']:
                raise ValueError('Pooled table drift ' + key)
        if 'aggregate' in data:
            sections = checked_sections(key, data, base)
            expected = [f'# {key} • {data["disposition"]}', ''] + [
                f'{n}. {body}' for n, body in enumerate(sections, 1)]
            if week != 21 or expected != lines:
                raise ValueError('Aggregate report drift ' + key)
        cells = [data[t] for t in ('question','disposition','summary','limit')]
        if any('|' in v or '\n' in v for v in cells):
            raise ValueError('Unsafe digest cell')
        summary.append('| [%s](r48/%s.md) | %s |' % (key, key, ' | '.join(cells)))
    return summary


def build(check=False):
    specs = json.loads(SPECS.read_text(encoding='utf8'))
    extra=json.loads((OUT/'earlier.json').read_text(encoding='utf8'))
    if specs.keys() & extra.keys():
        raise ValueError('Duplicate study registration')
    specs.update(extra)
    locks = json.loads(SEALED.read_text(encoding='utf8'))
    if set(locks) != {k for k,s in specs.items() if s['class'] == 'S'}:
        raise ValueError('Missing or unregistered sealed publication')
    digest = ['# Held results digest', '', 'Each interval and size comes from the linked aggregate table. A withheld entry reports its native disposition. The inventory tracks earlier studies awaiting reports.', '',
              '| Study | Week | Question | Verdict | Headline estimate [interval] and size | Limit | Release | Report |',
              '|---|---:|---|---|---|---|---|---|']
    expected = {}
    for key,s in sorted(specs.items(),key=lambda item: (-item[1]['week'],item[0])):
        if len(s['short'].split()) > 15 or not (ROOT / s['record']).is_file():
            raise ValueError(key + ': invalid question or record')
        rows = rows_for(key,s,locks)
        expected[OUT / (key + '.md')] = render(key,s,rows)
        ref = s.get('headline')
        if ref is None:
            headline = s.get('no_headline', 'Withheld; analytical size unavailable')
        else:
            r = next(row for row in rows if row['quantity'] == ref)
            headline = f"{r['quantity']}: {effect(r)}, {r['size']} {r['unit']}"
        digest.append(f"| {key} | {s['week']} | {s['short']} | {s['verdict']} | {headline} | {s['limit']} | {s['status']} | [Report](r48/{key}.md) |")
    missing = [key for key in inventory_ids() if key not in specs]
    status = (f'{len(missing)} earlier entries await reconciliation of the aggregate sheets or withholding receipts.'
              if missing else 'Every inventoried earlier entry has a report.')
    digest += ['', status + ' [Earlier inventory](HELD_RESULTS_INVENTORY.md).']
    digest.extend(week19_digest())
    for week in (20, 21, 22):
        digest.extend(preflight_digest(week))
    expected[DIGEST] = '\n'.join(digest) + '\n'
    for path, content in expected.items():
        data = content.encode('utf8')
        if check:
            if not path.is_file() or path.read_bytes() != data:
                raise ValueError(f'Generated report differs: {path.name}')
        elif not path.is_file() or path.read_bytes() != data:
            path.write_bytes(data)
    print(f'{len(specs)} reports, {len(locks)} class S checks, {len(missing)} earlier entries awaiting reports')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    build(ap.parse_args().check)
