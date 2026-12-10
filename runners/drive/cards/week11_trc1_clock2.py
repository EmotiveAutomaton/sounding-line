"""Round 42 source adapter. DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2 and 3. Gates, null/alternative/direction: An undocumented field falsely raises support if admitted by name. Under the null,
an absent item or unqualified category yields no fit. Under the alternative the provider
defines the item, its administration and its scale, and distinct respondents contribute.
Failure direction: wrongly treating fear as stress yields a false positive for stress-item availability. Including skipped answers inflates occasion support. Verdict bands per arm, exhaustive: bound, absent, or unresolved.
A binding describes the design and issues no scientific verdict.
"""
from pathlib import Path
from . import week11_bindings_clock as binding
from runners.stage14.common import atomic,read,filehash
def base(unit):
    if not unit.endswith('-bind-clock2'):raise ValueError(unit)
    return unit.removesuffix('-clock2')
def fixture():
    b=binding.fixture()
    assert base("TRC1-bind-clock2") in binding.UNITS and base("RGE1-bind-clock2") in binding.UNITS
    return dict(binding=b,dispatcher_name_matches_binding=True)
def run(unit,d,mode):
    binding.run(base(unit),d,mode)
    p=d/"execute_SUMMARY.json";v=read(p);assert v["unit"]==base(unit);v["unit"]=unit;atomic(p,v)
def check(unit,d):return binding.check(unit,d)
def design(unit):
    d=binding.design(base(unit));d["inputs"].append(Path(binding.__file__));return d
