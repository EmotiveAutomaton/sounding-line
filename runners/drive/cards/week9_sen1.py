"""SEN1 diary units registered in the Round 40 addendum."""
from .week9_r40 import check
from . import week9_r40_diary_variants as variants

fixture = variants.fixture


def design(unit):
    if not unit.startswith('SEN1-'):
        raise ValueError('Unit belongs to another card')
    return variants.design(unit)


run = variants.run
