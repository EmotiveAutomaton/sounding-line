"""Run the registered Round 40 within-rater shuffle control."""
from . import week9_dating_checks as dating
from .week9_r40 import check

fixture = dating.fixture


def design(unit):
    if unit != dating.SHUFFLE:
        raise ValueError('Unregistered shuffle unit')
    return dating.design(unit)


run = dating.run
