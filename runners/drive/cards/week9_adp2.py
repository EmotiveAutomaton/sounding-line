"""Week 9 ADP2 entry; see the registered row design."""
from . import week9_phone as science
from .week9_local import checked as check


def design(unit):
    return science.design("ADP2", unit)


fixture = science.fixture


def run(unit, directory, mode):
    science.run("ADP2", unit, directory, mode)
