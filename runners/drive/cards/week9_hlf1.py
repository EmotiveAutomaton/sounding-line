"""HLF1 diary units registered in the Round 40 addendum."""
from .week9_r40 import check
from . import week9_r40_diary_variants as variants, week9_dating_checks as dating
from . import week9_phone_controls as phone

def fixture():
    return {**variants.fixture(), **dating.fixture(), 'phone':phone.fixture()}


def design(unit):
    if not unit.startswith('HLF1-'):
        raise ValueError('Unit belongs to another card')
    if unit in phone.SPLITS:
        return phone.design(unit)
    return (dating if unit in dating.SPLITS else variants).design(unit)


def run(unit,directory,mode):
    if unit in phone.SPLITS:
        return phone.run(unit,directory,mode)
    return (dating if unit in dating.SPLITS else variants).run(unit,directory,mode)
