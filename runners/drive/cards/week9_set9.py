"""Week 9 SET9 entry; see the registered row design."""
from . import week9_dating as science
from .week9_local import checked as check


def design(unit):
    if unit == "SET9-dating-recovered":
        return science.design("SET9","SET9-dating") | {"requires":["SET1-operator-replay-libraries"]}
    return science.design("SET9", unit)


fixture = science.fixture


def run(unit, directory, mode):
    science.run("SET9", unit, directory, mode)
