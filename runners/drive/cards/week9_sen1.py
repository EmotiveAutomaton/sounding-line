"""SEN1 diary units registered in the Round 40 addendum."""
from .week9_r40 import check
from . import week9_r40_diary_variants as variants, week9_sen1_phone as phone


def fixture():
    return {**variants.fixture(), **phone.fixture()}


def design(unit):
    if not unit.startswith('SEN1-'):
        raise ValueError('Unit belongs to another card')
    return (phone if unit in phone.UNITS else variants).design(unit)


def run(unit,directory,mode):
    return (phone if unit in phone.UNITS else variants).run(unit,directory,mode)
