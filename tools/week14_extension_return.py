"""File the supplement through the Sunday publisher, retaining its pinned baseline."""
import argparse
import re
from tools import week14_extension as ext, week14_sunday_return as sunday

filing = sunday.filing
BASELINE = '574da30657023623f4c2f38e8e33b21bb995e06a'


def continuation():
    plans = [p for p in (ext.STATE/'blocks').glob('*/PLAN.json') if 'extension' in ext.read(p)]
    ext.w.require(len(plans) == 1,'Expected one reviewed continuation')
    plan = ext.read(plans[0])
    items = plan['items']
    ext.w.require(plan['clock'] == ext.WINDOW and plan['extension'] == ext.w.digest(items)
                  and [i['unit'] for i in items] == list(ext.NEW), 'Plan scope')
    originals = ext.prior_reviews()
    for item in items:
        u = item['unit']
        p = ext.STATE/'reviews'/item['review']
        r = ext.read(p)
        original, sha = originals[u]
        ext.w.require(item['hash'] == ext.filehash(p) and r['unit'] == u == item['attempt']
                      and r['extension']['original'] == sha and r['clock'] == ext.WINDOW
                      and r['extension']['launcher'] == ext.filehash(ext.REPO/'tools/week14_extension.py')
                      and r['extension']['authorization'] == ext.filehash(ext.NOTE)
                      and r['extension']['forecast'] == ext.units[u][3]
                      and dict(ext.read(original),clock=ext.WINDOW,extension=r['extension']) == r,
                      'Changed extension review')
        reservation = ext.RAW/u/'RESERVATION.json'
        if reservation.exists():
            res = ext.read(reservation)
            ext.w.require(res['review'] == item and res['deadline'] == ext.DRAIN,
                          'Reservation on another clock')
    return plan


def report_states(status, records, at):
    """Only the confirmed continuation uses the second window."""
    result = dict(status)
    for u,state in status.items():
        if state != 'ready' or u in records:
            continue
        freeze,drain = (ext.FREEZE,ext.DRAIN) if u in ext.NEW else ext.SUNDAY[:2]
        if at >= min(freeze,drain - 2*ext.units[u][3] - 120):
            result[u] = 'held clock'
    return result


def build():
    continuation()
    original = filing.report_states
    filing.report_states = report_states
    try:
        sunday.build()
    finally:
        filing.report_states = original
    text = filing.RELEASE.read_text(encoding='utf8')
    text = re.sub(r' -?[0-9.]+ hours to Sunday handoff\.', '', text, count=1)
    text = text.replace('The prior Sunday return remains due.', 'The Sunday handoff has its own schedule.')
    header = '## Admission and accounting'
    ext.w.require(text.count(header)==1,'Missing admission section')
    link = f'https://github.com/EmotiveAutomaton/sounding-line/blob/{BASELINE}/docs/exchange/WEEK14_RETURN.md'
    note = (f'The [Sunday analysis snapshot]({link}) contains 183 registered results. '
            'The [24 additional simulations](../design/stage-15/week14/EXTENSION.md) '
            'retain the original CPU account. Their start window closes Monday at 14:00 UTC '
            'and work stops by 15:30 UTC. All other Sunday deadlines stand.')
    filing.RELEASE.write_bytes(text.replace(header,header+'\n\n'+note).encode('utf8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirm', action='store_true')
    if parser.parse_args().confirm:
        continuation()
        filing.confirm()
    else:
        build()
