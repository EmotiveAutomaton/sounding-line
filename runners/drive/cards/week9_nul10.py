"""Run the registered Round 40 within-person shuffle controls."""
from . import week9_dating_checks as dating, week9_nul10_diaries as diaries
from .week9_r40 import check

def fixture():
    return dict(dating.fixture(), diary=diaries.fixture())


def design(unit):
    if unit in diaries.PARENTS:
        return diaries.design(unit)
    if unit != dating.SHUFFLE:
        raise ValueError('Unregistered shuffle unit')
    return dating.design(unit)


def run(unit, directory, mode):
    operator = diaries if unit in diaries.PARENTS else dating
    return operator.run(unit, directory, mode)
