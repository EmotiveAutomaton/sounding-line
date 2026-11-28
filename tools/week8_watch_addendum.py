"""Register final produces for the November 28 roster in the existing watcher."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash,read,atomic
from tools import codex_watch as watch, week8_successors as chain, week8_prepare_dq_follow as follow
from tools import week8_local_queue as local, week8_spark_queue as spark


def register():
    state=chain.STATE
    manifest=state/'ADDENDUM_WATCH_PRODUCES.json'
    units={}
    for path in (state/'reviews').glob('*.json'):
        spec=read(path)
        if spec['card'] not in chain.GEAR.ADDENDUM_LIMITS or spec['unit']!=path.stem:continue
        area=spark.SHARED if 'tables' in spec else local.BASE
        if not (area/(path.stem+'.hold.json')).exists():units[path.stem]=area
    for card in chain.pool.SOURCES:units[card+'-verified-diary-pool']=local.BASE
    for name in (chain.FIXTURE,chain.HISTORY,chain.SPEECH,follow.REHEARSAL):units[name]=spark.SHARED
    for mode in follow.MODES:
        for index in (2,3):units[follow.next_name(mode,index)]=spark.SHARED
    paths={chain.OPERATIONS/'CHECK.inspection.json'}
    for name,area in units.items():
        for terminal in ('COMPLETE.json','FAILED.json','PAUSED.json'):paths.add(chain.GEAR.ROOT/name/terminal)
        paths.add(chain.OPERATIONS/(name+'.inspection.json'))
        paths.add(area/(name+'.hold.json'))
    rel=lambda p:p.relative_to(ROOT).as_posix()
    # A manifest row names one final produce. Existing registrations and delivered events survive refresh.
    previous=read(manifest) if manifest.is_file() else {}
    rows={**previous,**{rel(path):{'produces':rel(path)} for path in paths}}
    config_path=watch.STATE/'watch.json'
    before=filehash(config_path);config=read(config_path)
    if previous!=rows:atomic(manifest,rows)
    entry=rel(manifest)
    if entry not in config.get('manifests',[]):
        config['manifests']=[*config.get('manifests',[]),entry]
        if filehash(config_path)!=before:raise ValueError('Watcher configuration changed during registration')
        watch.atomic_json(config_path,config)
    current=read(config_path)
    if entry not in current.get('manifests',[]) or read(manifest)!=rows:
        raise ValueError('Watcher registration did not persist')
    print('Watching',len(units),'addendum units and',len(rows),'terminal and inspection paths')


if __name__=='__main__':register()
