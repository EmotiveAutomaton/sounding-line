"""Week 9 SET9 entry; see the registered row design."""
from . import week9_dating as science
from .week9_local import checked as check


def design(unit):
    if unit in ("SET9-dating-recovered", "SET9-dating-recovered-FM"):
        return science.design("SET9","SET9-dating") | {"requires":[]}
    return science.design("SET9", unit)


fixture = science.fixture


def run(unit, directory, mode):
    science.run("SET9", unit, directory, mode)
