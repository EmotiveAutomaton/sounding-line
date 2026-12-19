"""Check whether planned speech-take order separates from addressee in CRV1.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null of no independent variation
in order, adjusting for position consumes the condition contrast. Under the
alternative, counterbalanced orders can identify both coefficients. Failure direction:
mistaking a condition letter for an independent session clock.
Verdict bands per arm, exhaustive: a confounded planned order and absent actual
session logs leave the registered adjustment undecided. A new documented clock
requires a fresh binding before any refit. This unit uses metadata only.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week11_income_gear as gear


UNIT = 'TAUD-CRV1-pitch-bind'
SOURCE = 'Hilton, Moser and Mehr v1 recording protocol, clip dictionary and archive source review'
REQUEST = 'DC-20261214-TAUD-CRV1'


def pins(unit):
    if unit != UNIT:
        raise ValueError(unit)
    state = gear.REPO / '.agent-state'
    archive = Path(read(state / 'data_collection_root.json')['root'])
    source = archive / 'open/hilton-moser-vocalizations'
    return {
        state / 'drive-20261209/week11/block-82/corpus-protocol.pdf': 'c9da93835735733cb5a71db5c9587b0c53f6462a3dfe62880142acc22b0636a0',
        archive / '_handoffs/repo-requests' / REQUEST / 'RETURN.md': '4d616380491b9eef86b74986b09b23316908483503eba67c91476799a7fae89f',
        source / 'SOURCE.json': '47251b448ef8d458ebdb50528826a1d4028299393e9899aeff246b699f5e1aef',
        source / 'raw/IDS-fieldsites.csv': 'e1561ee4c6fef531d0d458193611a69a6dee61d0848af19dc3ed48faadccab62',
    }


def ranks(infant_position, adult_position):
    # One within-person difference removes the speaker intercept. The remaining
    # columns represent the condition contrast and the change in take position.
    difference = np.subtract(infant_position, adult_position)
    columns = np.column_stack((np.ones(len(difference)), difference))
    return int(np.linalg.matrix_rank(columns)), columns.shape[1]


def fixture():
    if ranks([2, 2], [4, 4]) != (1, 2) or ranks([2, 4], [4, 2]) != (2, 2):
        raise ValueError('Fixed-order or counterbalanced paired fixture failed')
    return {'fixed_order_rank': 1, 'counterbalanced_rank': 2}


def bind(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    # Procedure 3(b) and 3(d) in the reviewed protocol. No speaker records read.
    rank, width = ranks([2, 2], [4, 4])
    return dict(decision='could not say', cells=dict(infant_position=2, adult_position=4,
                planned_design_rank=rank, design_columns=width),
                missing=['actual take order','full session duration','total take count'],
                source_request=REQUEST)
