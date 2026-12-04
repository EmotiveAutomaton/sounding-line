"""SPD1 registered Round 40 keyed speed-dating comparison."""
from . import week9_r40_dating as dating
from .week9_local import checked as check
from .week9_r40_dating import fixture


def design(unit):
    return dating.design('SPD1', unit)


def run(unit,directory,mode):
    dating.run('SPD1',unit,directory,mode)

