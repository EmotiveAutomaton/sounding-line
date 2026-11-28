"""Target-image qualification of whole-part replay on invented TP72 records."""
import csv
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from runners.drive.cards.week6_sealed_support_v1 import SealedFailure
from runners.drive.sealed import week8_dq_continuation as follow
from runners.drive.sealed.week8_tp72_fixture import histories
from runners.drive.sealed.week8_tp72_job import original_speech


def rehearse(root,out,cfg):
    pilot=follow.pilot
    if cfg['target']:
        pilot.shell.check_image()
    if root.is_symlink() or {p.name for p in root.iterdir()}!={'payload'}:
        raise SealedFailure(21,'Invented-data mount required')
    payload=root/'payload'
    pilot.shell.verify_bundle(payload,cfg['payload'])
    sys.path.insert(0,str(payload))
    try:
        modules={k:importlib.import_module(k) for k in ('panels','history','conversation','rehearse72','made')}
        if any(Path(m.__file__).resolve().parent!=payload.resolve() for m in modules.values()):
            raise SealedFailure(21,'Unbound producer import')
        with TemporaryDirectory() as temp:
            d=Path(temp)
            archive,pins=histories(d,modules['made'])
            clean=d/'clean'
            people,groups=pilot.dp.repair(archive,pins,d,clean)
            excluded=set(json.loads((clean/'excluded_communities.json').read_bytes()))
            history_pilot=d/'baseline';history_pilot.mkdir()
            first=pilot.apply_reader('history',clean,history_pilot,modules,modules['panels'].Frozen(),people,[],excluded)
            replay_dir=d/'history-replay';replay_dir.mkdir()
            replay,owners=follow.reading('history',clean,replay_dir,modules,people,[],excluded,[0],lambda:None)
            if first!=replay or not owners:raise SealedFailure(14,'Constructed history prior cannot replay')

            sample=original_speech(modules['rehearse72'].invented_speech())
            data=[]
            counter=0
            for part in range(3):
                for row in sample:
                    while follow.dq.part_of('fixture-'+str(counter))!=part:counter+=1
                    person='fixture-'+str(counter);counter+=1
                    data.append(pilot.speech.Speaker(str(part)+'-'+row.conversation,person,row.turns,row.outcomes))
            universe=frozenset(r.speaker for r in data)
            def calculate(parts,where,known):
                where.mkdir()
                subset=follow.subset('conversation',data,None,set(parts),lambda:None)
                return follow.reading('conversation',subset,where,modules,universe,known,set(),parts,lambda:None)
            _,prior=calculate([0],d/'part0',[])
            final=None
            for prefix in ([1],[1,2]):
                for index in range(2):
                    result=calculate(prefix,d/f'part-{prefix[-1]}-{index}',prior)
                    if index and result!=final:raise SealedFailure(14,'Constructed prefix did not replay')
                    final=result
            files,owners=final
            expected=frozenset(r.speaker for r in data if follow.dq.part_of(r.speaker) in (1,2))
            if expected not in owners or any(not cohort<=expected for cohort in owners):
                raise SealedFailure(14,'Constructed union differs from its people')
            for name,blob in files.items():
                rows=list(csv.DictReader(blob.decode('utf8').splitlines()))
                if any(int(r['first_part'])!=1 or int(r['last_part'])!=2 for r in rows):
                    raise SealedFailure(14,'Constructed prefix has incorrect bounds')
                with (out/name).open('xb') as f:f.write(blob)
    finally:
        sys.path.remove(str(payload))
