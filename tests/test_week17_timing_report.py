"""Timing report checks on artificial metadata only."""
import pytest
from tools import week17_timing_report as timing


def test_timing_schema():
    fields = dict(checked=['AB', 'BC'], release=False, screened=['loss','retirement','widowhood'],
                  reason='Unverified assessment order', charged=9)
    row = dict(scope='source timing', release=False, assessed_intervals=2, passes=2, charged=18)
    obj = dict(unit=timing.KEY, status='held', sample=3, rows=[row])
    timing.verify_status(obj, fields)
    for updated in (dict(fields, release=True), dict(fields, checked=['AB']), dict(fields, charged=7)):
        with pytest.raises((ValueError, RuntimeError, AssertionError)):
            timing.verify_status(obj, updated)
    for bad in (dict(obj, sample=100), dict(obj, rows=[dict(row, estimate=0)]), dict(obj, status='fit')):
        with pytest.raises((ValueError, RuntimeError, AssertionError)):
            timing.verify_status(bad, fields)


def test_empty_table_only():
    assert timing.HEADER.splitlines() == [b'quantity,estimate,lower,upper,size,unit,observations,reading']
