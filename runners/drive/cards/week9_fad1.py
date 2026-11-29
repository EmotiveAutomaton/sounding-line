"""Week 9 FAD1 entry; see the registered row design."""
from . import week9_diaries as science
from .week9_local import checked as check


def design(unit):
    return science.design("FAD1", unit)


fixture = science.fixture


def run(unit, directory, mode):
    science.run("FAD1", unit, directory, mode)
