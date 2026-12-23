"""Projection of ConvoKit structure before any analysis.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import json
import zipfile
from .week16_inventory import safe
from .week15 import require


def member(z,name):
    found=[x for x in z.namelist() if safe(x) and x.endswith('/'+name)]
    require(len(found)==1,'Ambiguous conversation member')
    return found[0]


def archive(path):
    with zipfile.ZipFile(path) as z:
        with z.open(member(z,'conversations.json')) as f:
            conv=json.load(f)
        yield conv
        with z.open(member(z,'utterances.jsonl')) as f:
            for line in f:
                row=json.loads(line)
                require(row.get('conversation_id',row.get('root')) in conv,'Unmapped conversation')
                yield row
