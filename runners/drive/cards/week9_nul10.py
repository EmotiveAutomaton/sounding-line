"""Run the registered Round 40 within-person shuffle controls."""
from . import week9_dating_checks as dating, week9_nul10_diaries as diaries
from . import week9_phone_controls as phone
from . import week9_personal_nulls as personal
from . import week9_diary_item_nulls as items, week9_dating_choice_nulls as choices
from .week9_r40 import check

def fixture():
    return dict(dating.fixture(), diary=diaries.fixture(), phone=personal.fixture(), items=items.fixture(), choices=choices.fixture())


def design(unit):
    if unit in choices.PARENTS:
        return choices.design(unit)
    if unit in items.PARENTS:
        return items.design(unit)
    if unit in personal.UNITS:
        return personal.design(unit)
    if unit==phone.NULL:
        return phone.design(unit)
    if unit in diaries.PARENTS:
        return diaries.design(unit)
    if unit != dating.SHUFFLE:
        raise ValueError('Unregistered shuffle unit')
    return dating.design(unit)


def run(unit, directory, mode):
    if unit in choices.PARENTS:
        return choices.run(unit,directory,mode)
    if unit in items.PARENTS:
        return items.run(unit,directory,mode)
    if unit in personal.UNITS:
        return personal.run(unit,directory,mode)
    if unit==phone.NULL:
        return phone.run(unit,directory,mode)
    operator = diaries if unit in diaries.PARENTS else dating
    return operator.run(unit, directory, mode)
