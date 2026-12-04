"""INV4 uses the registered Round 40 diary analysis and its constructed checks."""
from . import week9_r40_diaries as diaries
from . import week9_r40_status_clock as complete_clock
from .week9_r40 import check
from .week9_r40_status_clock import fixture


def design(unit):
    if unit.endswith('-all-prompts'):
        return complete_clock.design('INV4', unit)
    return diaries.design('INV4', unit)


def run(unit, directory, mode):
    if unit.endswith('-all-prompts'):
        return complete_clock.run('INV4', unit, directory, mode)
    diaries.run('INV4', unit, directory, mode)

