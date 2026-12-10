"""Round 42 source adapter. DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2 and 3. Gates, null/alternative/direction: An undocumented field falsely raises support if admitted by name. Under the null,
an absent item or unqualified category yields no fit. Under the alternative the provider
defines the item, its administration and its scale, and distinct respondents contribute.
Failure direction: wrongly treating fear as stress yields a false positive for stress-item availability. Including skipped answers inflates occasion support. Verdict bands per arm, exhaustive: bound, absent, or unresolved.
A binding describes the design and issues no scientific verdict.
"""
from pathlib import Path
from . import week11_bindings_clock as binding
fixture=binding.fixture
run=binding.run
check=binding.check
def design(unit):
    d=binding.design(unit);d["inputs"].append(Path(binding.__file__));return d
