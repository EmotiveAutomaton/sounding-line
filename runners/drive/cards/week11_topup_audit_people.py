"""Repeat the original D12 acceptance endpoint after dealing complete halves between writers.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: exchange whole second halves across writers
under the null. Under the alternative the matched positive correlation exceeds
the upper deal bound. Failure direction: sorting the two halves independently
can bias the matched correlation upward. Verdict bands per arm, exhaustive:
inside the deal interval is gone, below it is against the positive direction.
A positive excess without a matched made world remains could not say.
"""
from pathlib import Path

import numpy as np
from runners.stage14.common import filehash, read
from . import menus_d12 as original, week11_topup_taud as audit, week11_topup_worlds as worlds

FOLDER=audit.ROOT.parent/'drive-wave-20261017-w1'/'D12'
PUBLIC=audit.STAGE/'DRIVE'/'D12.json'


def deal(values, seed):
    rng=np.random.default_rng(seed)
    return np.asarray([original.correlation(values[:,0],values[rng.permutation(len(values)),1])
                       for _ in range(200)],dtype=float)


def design(unit):
    verified=read(PUBLIC)['verification']
    pins={FOLDER/'COMPLETE.json':verified['complete_sha256'],FOLDER/'PLAN.json':verified['plan_sha256'],
          FOLDER/'output/SUMMARY.json':verified['summary_sha256']}
    synthetic=np.column_stack([np.arange(32.),np.arange(32.)])
    shuffled=deal(synthetic,43)
    if len(shuffled)!=200 or np.quantile(shuffled,.975)>=original.correlation(*synthetic.T):
        raise ValueError('The constructed perfectly matched roster must exceed shuffled halves')
    return dict(source='Original verified D12 acceptance profiles on both session halves',cap=180,peak=.18,
                inputs=[*pins,PUBLIC,Path(__file__),Path(original.__file__)],expected=pins,operations=['execute','verify'],
                requires=['TAUD-class','TAUD-SL-D11'])


def run(unit,d,mode):
    item=next(r for r in read(audit.ROOT/'TAUD-class/execute_SUMMARY.json')['rows'] if r['study']=='SL-D12-accept')
    if item['form']!='B' or item['status']!='audit required':raise ValueError('Incorrect audit route')
    record=read(FOLDER/'output/SUMMARY.json')
    people=record['profiles']
    if len({p['writer'] for p in people})!=len(people) or len(people)!=record['writers']:
        raise ValueError('Original split-half support changed')
    values=np.asarray([[h['accept'] for h in p['halves']] for p in people],dtype=float)
    point=original.correlation(*values.T)
    if not np.isclose(point,read(PUBLIC)['accept_reliability']['effect'],rtol=0,atol=1e-12):
        raise ValueError('The matched roster did not reproduce the registered acceptance result')
    null=deal(values,43)
    lo,hi=map(float,np.quantile(null,[.025,.975]))
    result=dict(people=len(people),deals=len(null),original=record['accept_reliability'],null95=[lo,hi],
                excess=point-hi,reading='gone' if point<=hi else 'could not say',
                world='No matching D12 acceptance-rate world was found in the pinned bundles.',
                limit='This comparison measures repeatability of accepting suggestions across recorded sessions.')
    if mode=='execute':
        worlds.summary(d,unit,**result)
    else:
        first=read(d/'execute_SUMMARY.json')
        if any(first[k]!=v for k,v in result.items()):raise ValueError('Second deal differs from the first')
        from runners.stage14.common import freeze
        freeze(d/'verify_SUMMARY.json',dict(unit=unit,verified=True,draws=200,summary_sha256=filehash(d/'execute_SUMMARY.json')))
