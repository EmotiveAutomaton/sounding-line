"""Review the timing hold without reopening MIDUS records.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: replacing absent clocks by interview dates
can create or mask a post-event association. Verify both timing screens.
Verdict bands per arm, exhaustive: file only the authenticated timing hold.
Reject changed inputs, estimates and participant counts. No disclosure query.
"""
import hashlib
import time
from pathlib import Path

from runners.drive.cards import week17 as w, week17_family_pair as timing
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO, filehash, freeze, now, read
from tools import r48_reports as rr
from tools.week11_reports import save
from tools.week17_batch_reports import receipt

NAME = 'PERSON-4'
KEY = 'W17-' + NAME
HEADER = (','.join(rr.FIELDS) + '\n').encode()


def verify_status(obj, checked):
    require(checked['checked'] == ['AB', 'BC'] and checked['release'] is False
            and checked['reason'] == 'Unverified assessment order'
            and checked['screened'] == ['loss', 'retirement', 'widowhood']
            and obj['unit'] == KEY and obj['status'] == 'held' and obj['sample'] == 3
            and obj['rows'] == [dict(scope='source timing', release=False,
                                      assessed_intervals=2, passes=2, charged=2*checked['charged'])],
            'Expected an unscored dictionary audit')


def project():
    folder, meta, obj = receipt(NAME, [NAME])
    pin = read(folder/'RESERVATION.json')['review']['review']
    module = Path(timing.__file__).resolve()
    require(read(w.STATE/'reviews'/pin)['pins'][str(module)] == filehash(module)
            and timing.assemble(KEY, folder, meta['review'], replay=True) == obj,
            'Timing proof changed')
    verify_status(obj, read(folder/'cell-timing.json')['data'])
    title = 'Do baseline traits predict more change after a major life event?'
    spec = dict(week=17, question=title, short=title,
                prediction='Traits should predict more change following involuntary job loss, retirement or widowhood than over a stable period.',
                source='MIDUS questionnaire dictionaries. The retained terms require confidentiality and restrict small cells and redistribution.',
                sample='The audit covered the dictionaries for all three waves. No participant responses entered the audit.',
                method='Check the timing fields twice for each adjacent wave pair. A valid comparison requires a baseline assessment before the event and a later assessment after it.',
                verdict='Source hold',
                basis='The first wave documents a return month. The subsequent dictionaries do not establish questionnaire return dates. Neither adjacent pair establishes the required order.',
                limit='Fieldwork periods and telephone interview dates cannot establish when respondents completed their questionnaires. The prediction remains untested.',
                withheld='The source timing check stopped the analysis before participant selection. No disclosure request was made. Reopening requires authenticated assessment dates and a dated event with comparable stable controls. Any fit must preserve family resampling and historical disclosure checks.',
                status='Held for assessment dates', no_headline='Unmeasured because assessment order is unknown',
                record=(w.PUB/(NAME+'.json')).relative_to(REPO).as_posix(), **{'class':'S'})
    record = dict(meta, scope='support', table_sha256=hashlib.sha256(HEADER).hexdigest(),
                  disposition=spec['verdict'], released_rows=0)
    return spec, record


def prepare():
    spec, record = project()
    out = rr.OUT/(KEY+'.csv')
    label = w.PUB/(NAME+'.json')
    specs, locks = read(rr.SPECS), read(rr.SEALED)
    require((not out.exists() or out.read_bytes() == HEADER)
            and (not label.exists() or read(label) == record)
            and specs.get(KEY, spec) == spec
            and locks.get(KEY, record['table_sha256']) == record['table_sha256'],
            'Earlier projection changed')
    if not out.exists():
        out.write_bytes(HEADER)
    locks[KEY] = record['table_sha256']
    require(rr.rows_for(KEY, spec, locks) == [], 'Unexpected numerical disclosure')
    specs[KEY] = spec
    save(label, record)
    save(rr.SEALED, locks)
    save(rr.SPECS, specs)


if __name__ == '__main__':
    try:
        prepare()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(), kind='Questionnaire timing report', cpu_seconds=time.process_time()))
