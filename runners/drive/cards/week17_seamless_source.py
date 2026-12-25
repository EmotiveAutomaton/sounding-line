"""Outcome-blind support for the Seamless branch of SOCIAL-1.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null counting a returning
speaker twice can increase support. Under the alternative losing a prompt
key can lower coverage. Keep each speaker in one shard and require exact
raw joins, native WAV checks, the complete partner graph and replay.
Verdict bands per arm, exhaustive: reject source drift and disagreements.
Record structural counts only, withhold unsuitable and unresolved contexts.
"""
from collections import Counter, defaultdict
import csv
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from runners.stage14.common import REPO, read, filehash, now, freeze, atomic
from .week15 import require, digest
from . import week17 as w, week17_context_support as prior, week17_seamless_timing as turns

prompts = prior.prompts
view = turns.view
PARENTS = prior.PARENTS
UNITS = ['W17-Seamless-timing-'+str(j) for j in range(1,6)]
COVER = w.STATE/'inspections/context-verification-1798142100633696900.json'
OLD = w.RAW/prior.UNITS[0]
EXPECTED = 'eb2cbe25a62b2399a8728aaf531db1615aba9e9405e898b4c0cc3186ca7cb807'


def original():
    prior.original()
    require(filehash(COVER) == EXPECTED, 'Structural review')
    proof = read(COVER)
    terminal = read(OLD/'COMPLETE.json')
    item = read(OLD/'RESERVATION.json')['review']
    signed = w.STATE/'reviews'/item['review']
    require(proof['runs'][0]['unit'] == item['unit'] == prior.UNITS[0] == terminal['unit']
            and proof['runs'][0]['complete'] == filehash(OLD/'COMPLETE.json')
            and filehash(signed) == proof['runs'][0]['review'] == terminal['review'] == item['hash']
            and terminal['verified'] and all(terminal[k+'_sha256'] == filehash(OLD/(k.upper()+'.json'))
                                            for k in ('checks','result','cost'))
            and read(OLD/'CHECKS.json')['files'] == {'cell-support.json':filehash(OLD/'cell-support.json')}
            and prior.assemble(prior.UNITS[0],OLD,item['hash'],True) == read(OLD/'RESULT.json')
            and read(OLD/'cell-support.json')['data']['counts'] == proof['totals']['Seamless'],
            'Context receipt')
    return signed


def inputs(u):
    require(u in UNITS, 'Unknown group')
    signed = original()
    return [*prior.inputs(prior.UNITS[0]), COVER, signed,
            *(OLD/k for k in ('RESULT.json','COST.json','CHECKS.json','COMPLETE.json',
                              'RESERVATION.json','cell-support.json','WORK.json')),
            *(Path(q.__file__) for q in (turns,turns.pitch,turns.check,turns.grid,
                                        turns.grid.ptr,prior,view,view.audit,view.sup,view.h)),
            w.DESIGN/'SOCIAL_PITCH.md',w.DESIGN/'SEAMLESS_TIMING.md',
            REPO/'tests/test_week17_seamless_source.py',REPO/'tools/week17_seamless_source.py']


def fixture(u):
    require(u in UNITS, 'Wrong timing operator')
    x = .25*np.sin(2*np.pi*200*np.arange(16000)/8000.)
    signals = {'a':([dict(start=.1,end=.8)],96000), 'b':([dict(start=1.,end=1.9)],96000)}
    counts = turns.paired_turns(signals,{'a':x,'b':x},'r',1,1)
    require(counts == {'a':[1,1,0], 'b':[1,1,1]}, 'Synthetic clean turn')
    require(turns.repeated([('p',0,('x','y')),('p',1,('y','x'))]) == (1,1), 'Recurrence')
    return dict(partner=True, repeat=True, release=False)


def partition(pairs):
    people = Counter(prompts.join(k)[2] for pair in pairs for k in pair)
    assignment, sizes = prompts.bind.alloc(people)
    require(min(sizes) > 0, 'Missing group')
    chunks = [[] for _ in UNITS]
    visits = defaultdict(set)
    for pair in pairs:
        require(len(pair) == 2 and len({prompts.join(k)[2] for k in pair}) == 2,
                'Incomplete or duplicate pair')
        for worker in sorted({assignment[prompts.join(k)[2]] for k in pair}):
            keys = [k for k in pair if assignment[prompts.join(k)[2]] == worker]
            chunks[worker].append((pair,keys))
            for k in keys:
                visits[prompts.join(k)[2]].add(worker)
    planned = [k for batch in chunks for _,keys in batch for k in keys]
    require(all(len(s)==1 for s in visits.values()) and len(set(planned)) == len(planned)
            and sorted(planned) == sorted(k for pair in pairs for k in pair)
            and sizes == [sum(len(keys) for _,keys in batch) for batch in chunks],
            'Repeated or missing focal assignment')
    return chunks


def layout():
    tasks, roster, text, audio = prompts.source_paths()
    with tasks.open(encoding='utf-8-sig',newline='') as stream:
        rows = list(csv.DictReader(stream))
    contexts, totals = prompts.crosswalk(rows)
    require(totals == {**prompts.JOINT,**prompts.EVALUATION} and len(contexts) == 1312, 'Task edition')
    style = {r['prompt_hash']:tuple(sorted((r['ipc_a'],r['ipc_b']))) for r in rows}
    with roster.open(encoding='utf-8-sig',newline='') as stream:
        inventory = [(v['file_id'],v['label']) for v in csv.DictReader(stream)]
    keys = [k for k,_ in inventory]
    require(len(keys)==129370, 'Missing speaker graph')
    graph = prompts.links(keys)
    pairs = prompts.paired(keys,contexts)
    active = {k for pair in pairs for k in pair}
    require(len(pairs)==106 and len(active)==212 and all(t=='improvised' for k,t in inventory if k in active)
            and all(graph[a]==graph[b] for a,b in pairs), 'Selected graph')
    seen = [(prompts.join(k)[2],graph[k],contexts[prompts.join(k)[1]]) for k in active]
    old = read(COVER)['totals']['Seamless']
    require(old['manifest']==len(active) and
            prompts.variation(seen)==(old['usable_people'],old['usable_components']), 'Prior support')
    folds, _ = prompts.bind.alloc(Counter(graph.values()))
    index = defaultdict(dict)
    for path, tag in ((text,'vad'), (audio,'audio')):
        for item in read(path)['files']:
            p = Path(item['path'])
            if p.name.startswith('._') or p.stem not in active or p.parent.name!=tag:
                continue
            require(p.stem not in index[tag] and item['bytes']>0 and len(item['sha256'])==64
                    and view.sup.safe(item['path']) and p.parts[:2]==('open',path.parent.name),
                    'Recording manifest changed')
            index[tag][p.stem] = (path.parent.resolve(),item)
        require(set(index[tag])==active, 'Missing assignment')
    return partition(pairs), index, {k:folds[graph[k]] for k in active}, contexts, style


def waveform(root,item):
    """Hash each manifest member before decoding. No raw sample leaves the process."""
    key = Path(item['path'])
    require(view.sup.safe(item['path']) and key.parts[:2]==('open',root.name)
            and key.suffix.lower()=='.wav', 'Non-audio member')
    p = (root/Path(*key.parts[2:])).resolve()
    require(p.is_relative_to(root) and p.stat().st_size==item['bytes']
            and filehash(p)==item['sha256'], 'Waveform identity')
    with p.open('rb') as stream:
        fmt = view.h.metadata(stream,item['bytes'])
    rate, raw = wavfile.read(p,mmap=True)
    require(fmt in ((3,1,48000,32),(1,1,48000,16)) and rate==turns.HZ and raw.ndim==1
            and raw.dtype in (np.dtype('int16'),np.dtype('float32')) and len(raw)>0, 'Audio type')
    x = raw.astype(np.float32)/32768 if raw.dtype==np.int16 else raw
    require(np.isfinite(x).all() and np.max(np.abs(x))<=4, 'Nonfinite or clipped source')
    return len(x), resample_poly(x,1,6).astype(float)


def measure(u,d):
    original()
    chunks,index,folds,contexts,style = layout()
    batch = chunks[UNITS.index(u)]
    planned = sum(len(keys) for _,keys in batch)
    counts = Counter(sides=0, turns=0, voiced=0, adjacent=0, unavailable=0, decoded=0)
    eligible = [[],[],[]]
    def tick():
        atomic(d/'WORK.json',dict(at=now(),reviewed=counts['sides'],decoded=counts['decoded'],planned=planned))
    tick()
    for pair,focal in batch:
        session,task,_ = prompts.join(pair[0])
        context = contexts[task]
        require(context in (0,1) and len({folds[k] for k in pair})==1 and
                all(prompts.join(k)[:2]==(session,task) for k in pair), 'Partner key')
        signals, samples = {}, {}
        for key in pair:
            person = prompts.join(key)[2]
            n, x = waveform(*index['audio'][key])
            intervals = view.lines(view.payload(*index['vad'][key]))
            signals[person] = intervals,n
            samples[person] = x
            counts['decoded'] += 1
            tick()
        support = turns.paired_turns(signals,samples,session,folds[pair[0]],context)
        for key in focal:
            person = prompts.join(key)[2]
            counts['sides'] += 1
            if not support:
                counts['unavailable'] += 1
                continue
            for i,tag in enumerate(('turns','voiced','adjacent')):
                counts[tag] += support[person][i]
                if support[person][i]:
                    eligible[i].append((person,context,style[task]))
        tick()
    support = [turns.repeated(dataset) for dataset in eligible]
    return dict(counts=dict(counts),planned=planned,partition=digest(chunks),
                group=digest(batch),variation=[list(row) for row in support])


def assemble(u,d,token,replay=False):
    require(u in UNITS, 'Unsupported shard')
    path = d/'cell-seamless.json'
    if not replay:
        data = measure(u,d)
        freeze(path,dict(unit=u,token=token,public=False,data=data,seal=digest(data)))
    record = read(path)
    data = record['data']
    c = data['counts']
    tick = read(d/'WORK.json')
    require(record['unit']==u and record['token']==token and record['public'] is False and
            set(data)=={'counts','planned','partition','group','variation'} and record['seal']==digest(data)
            and set(c)=={'sides','decoded','turns','voiced','adjacent','unavailable'}
            and all(type(n) is int and n>=0 for n in c.values())
            and c['sides']==data['planned']==tick['reviewed']==tick['planned']
            and c['sides']<=tick['decoded']==c['decoded']<=2*c['sides']<=424
            and c['sides']>0 and c['unavailable']<=c['sides']
            and c['turns']>=c['voiced']>=c['adjacent'] and len(data['variation'])==3, 'Bad receipt')
    prev = [c['sides']//2]*2
    for pair in data['variation']:
        require(len(pair)==2 and all(type(k) is int and 0<=k<=n for k,n in zip(pair,prev))
                and pair[0]>=pair[1], 'Non-nested support')
        prev = pair
    return dict(unit=u,sample=c['sides'],rows=[dict(checked=True,release=False)],
                limit='Context and turn coverage only. No fit, response, or release.')
