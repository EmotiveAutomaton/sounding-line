import json

import pytest

from runners.drive.cards import week8_gear as gear
from tools import week8_queue as queue


def test_addendum_pins_and_roster():
    assert gear.filehash(gear.AUTHORITY) == gear.PACKET_SHA256
    assert gear.filehash(gear.ADDENDUM) == gear.ADDENDUM_SHA256
    assert len(gear.ADDENDUM_LIMITS) == 14 and len(queue.ROWS) == 35
    assert gear.ROW_LIMITS['SAD1'] == 150000 and gear.ROW_LIMITS['ADM3'] == 40000
    assert gear.CEILING == 2000000 and gear.SEALED_LIMIT == 30


def test_research_and_fixture_limits_are_independent(tmp_path):
    def reservation(i, card, kind, unsubmitted=False):
        d = tmp_path/str(i)
        d.mkdir()
        (d/'RESERVATION.json').write_text(json.dumps(dict(card=card,invocation_kind=kind)))
        if unsubmitted:
            (d/'COST.json').write_text('{"never_submitted":true}')
    reservation(0,'TMP4','research',True)
    gear.check_addendum_call(tmp_path,'TMP4','research',20000)
    reservation(1,'TMP4','research')
    with pytest.raises(RuntimeError):
        gear.check_addendum_call(tmp_path,'TMP4','research',1)
    for i in range(4):
        reservation(i+2,'TMP5','rehearsal')
    with pytest.raises(RuntimeError):
        gear.check_addendum_call(tmp_path,'TMP6','rehearsal',1)
    gear.check_addendum_call(tmp_path,'TMP6','research',20000)
    with pytest.raises(ValueError):
        gear.check_addendum_call(tmp_path,'TMP6','research',20001)
