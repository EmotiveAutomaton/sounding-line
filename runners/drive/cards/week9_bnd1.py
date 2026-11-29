"""Week 9 BND1 entry; see the registered row design."""
from . import week9_dating as science
from .week9_local import checked as check


def design(unit):
    return science.design("BND1", unit)


fixture = science.fixture


def run(unit, directory, mode):
    science.run("BND1", unit, directory, mode)
