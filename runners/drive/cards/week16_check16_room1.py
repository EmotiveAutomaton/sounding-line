"""Independent DeliData support check using separate archive traversal and a room by role table.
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
import pandas as pd
from . import week16_audit as audit
from .week16_inventory import safe
from .week15 import require


def inputs(u):
    return audit.registered('ROOM-bind',[audit.source('deli-corpus','*.zip')])


def recount(rooms,records):
    cells=[]
    init=clocks=0
    for record in records:
        key=record['conversation_id']
        require(key in rooms,'Unknown discussion')
        meta=record['meta']
        kind=meta['message_type']
        if kind=='INITIAL':
            init+=1
        else:
            clocks+=int(record.get('timestamp') is not None)
            if record['speaker'] is not None:
                submitted=kind=='SUBMIT' and isinstance(meta.get('original_text'),str)
                cells.append((key,record['speaker'],submitted))
    t=pd.DataFrame(cells,columns=['room','role','submit'])
    by=t.groupby(['room','role']).submit.max().groupby(level='room').agg(['size','sum'])
    a=by[by['size'].between(3,5)]
    require(not any('initial_solution' in r.get('meta',{}) for r in rooms.values()),
            'Inspect new initial-solution field')
    return dict(rooms=len(rooms),eligible=len(a),seats=int(a['size'].sum()),
                submitted=int(a['sum'].sum()),final=int((a['size']==a['sum']).sum()),
                initial_records=init,dated=clocks,private_baselines=0)


def fixture(u):
    c=recount({'a':{},'b':{}},
        (dict(conversation_id=k,speaker=i,meta=dict(message_type='SUBMIT',original_text=''))
         for k in ['a','b'] for i in 'abcabc'))
    require(c['final']==2 and c['seats']==6,'Role aliasing')
    return dict(discussions=2,seats=6)


def independent():
    with zipfile.ZipFile(audit.source('deli-corpus','*.zip')) as z:
        def unique(name):
            matches=[f for f in z.infolist() if safe(f.filename) and f.filename.split('/')[-1]==name]
            require(len(matches)==1,'Unexpected archive layout')
            return matches[0]
        rooms=json.loads(z.read(unique('conversations.json')))
        with z.open(unique('utterances.jsonl')) as f:
            x=recount(rooms,(json.loads(line) for line in f))
    require(x['initial_records']<3 and x['dated']==0,'Recheck availability of independent priors')
    return audit.record(x['rooms'],x,'Private room priors cannot be reconstructed from later public activity.')


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,independent)
