"""Dispatcher entry for the independent Week 16 implementation.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
from . import week16_check16_person2 as independent

assemble=independent.assemble
fixture=independent.fixture


def inputs(u):
    return [Path(independent.__file__),*independent.inputs(u)]
