"""Audit the original S4(b) split-session pointer shares.

DESIGN CHECK. LESSONS 2, 3 and 5. A matched pair of variable shares
correlates perfectly in the fixture; reversing the pairs reverses its sign.
Independent writers give the cross-writer null. An unmatched denominator
could inflate repeatability. Keep the original whole halves and exclude a
writer only when either original half lacks an exclusive navigation menu.
At or below the dealt upper bound the positive reading is gone. Above it,
the result is inconclusive without a matching bundled made world.
"""
import gzip
import json
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week4_s4_menu_comparison as original
from . import week11_topup_audit_people as people
from . import week11_topup_taud as audit, week11_topup_worlds as worlds


SOURCE = audit.ROOT.parent / 'drive-week4-20261102/S4-menu-comparison'
PUBLIC = audit.STAGE / 'DRIVE/WEEK4_S4B_MENU_20261103.json'
BANK = 'output/PRIVATE_BANKS.json.gz'


def design():
    terminal = SOURCE / 'COMPLETE.json'
    pins = {terminal: read(PUBLIC)['complete_sha256'], SOURCE / BANK: read(terminal)['outputs'][BANK]}
    scale = np.linspace(0, 1, 24)
    paired = np.column_stack((scale, scale))
    if (not np.isclose(original.correlation(*paired.T), 1.)
            or not np.isclose(original.correlation(scale, scale[::-1]), -1.)
            or np.quantile(people.deal(paired, 43), .975) >= .99):
        raise ValueError('Constructed split-half navigation check failed')
    return dict(source='CoAuthor S4(b) verified exclusive-navigation shares by whole-session half',
                cap=180, peak=.2, requires=['TAUD-class'], operations=['execute'],
                inputs=[PUBLIC, Path(__file__), Path(__file__).with_name('week11_topup_audit_fit.py'),
                        Path(original.__file__), Path(people.__file__),
                        Path(people.original.__file__), *pins], expected=pins)


def run(unit, directory):
    with gzip.open(SOURCE / BANK, 'rt', encoding='utf8') as stream:
        profiles = json.load(stream)['writers']
    prior = read(PUBLIC)['summary']
    if len(profiles) != prior['writers'] or len({row['writer'] for row in profiles}) != len(profiles):
        raise ValueError('Original S4(b) writer roster differs')
    pairs = np.array([row['half_shares'] for row in profiles if None not in row['half_shares']], dtype=float)
    point = original.correlation(*pairs.T)
    if len(pairs) != prior['reliability_paired_writers'] or not np.isclose(point, prior['reliability'], rtol=0, atol=1e-12):
        raise ValueError('Original paired writer support or correlation differs')
    null = people.deal(pairs, 43)
    low, high = np.quantile(null, [.025, .975])
    worlds.summary(directory, unit, people=len(pairs), original=dict(effect=point, ci95=prior['reliability_ci95']),
                   deals=len(null), null95=[low, high], excess=point-high,
                   reading='gone' if point <= high else 'could not say',
                   world='No bundled null simulator matches exclusive pointer and keyboard menu profiles across session halves.',
                   limit='The logs record visible menu navigation. A hover event cannot establish where a writer looked.')
