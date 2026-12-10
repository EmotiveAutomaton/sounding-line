"""Round 42 TRC2. The shared, pinned trait-table implementation contains the design checks."""
from pathlib import Path
from . import week11_trc_tables as table
run=table.run
fixture=table.fixture
check=table.check
def design(unit):
    q=table.design(unit);q['inputs'].append(Path(table.__file__));return q
