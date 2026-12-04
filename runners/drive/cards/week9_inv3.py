"""INV3 uses the registered Round 40 diary analysis and its constructed checks."""
from . import week9_r40_diaries as diaries
from .week9_r40 import check
from .week9_r40_diaries import fixture


def design(unit):
    return diaries.design('INV3', unit)


def run(unit, directory, mode):
    diaries.run('INV3', unit, directory, mode)

