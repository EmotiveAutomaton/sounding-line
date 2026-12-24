"""C1 review of WAV identities and rating keys. No outcome columns or acoustic contrasts."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import json
import os
import time
import wave

import pandas as pd
from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import read, filehash, freeze, now

SLUG = 'crema-d-wav-multimodal'
REV = '1658cd342dff90010aa843eaeebd53610a08b1dc'


def check():
    root = Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve()
    dest = (root/'open'/SLUG).resolve()
    request = root/'_handoffs/repo-requests'/w.REQUEST
    handoff = read(request/'READY.json')
    [entry] = [e for e in handoff['entries'] if e['slug']==SLUG]
    require(dest.is_relative_to(root/'open') and entry['path']=='open/'+SLUG and
            handoff['commission']==w.REQUEST and SLUG in handoff['slugs'] and
            entry['r48_class']=='P' and entry['slot']=='C1' and entry['revision']==REV and
            entry['licence']=='ODbL 1.0 and DbCL 1.0' and entry['ready'] and
            entry['state']=='promoted', 'C1 source, revision or terms changed')

    def validate(row, parent):
        path = (root/row['path']).resolve()
        require(path.is_relative_to(parent) and path.stat().st_size==row['bytes'] and
                filehash(path)==row['sha256'], 'C1 file integrity')
        return path

    for key, name in [('manifest','MANIFEST.json'),('source','SOURCE.json'),('receipt','READY.json'),
                      ('schema','SCHEMA.json'),('clocks','CLOCK_CHECKS.json')]:
        require(validate(entry[key], dest)==dest/name, 'Unexpected C1 pin')
    docs = read(dest/'READY.json')['documents']
    for name in ('REPORTING_R48.md','LICENSE.txt','PREFLIGHT.json','CARD.md'):
        require(validate(docs[name], dest)==dest/name, 'C1 terms or coverage changed')
    require('Local archive use only' in (dest/'REPORTING_R48.md').read_text(encoding='utf8'),
            'Check permitted use')
    cl = read(dest/'CLOCK_CHECKS.json')
    validate(cl['unfiltered'], request/'checks'/'C1')
    source = read(dest/'SOURCE.json')
    require(source['revision']==REV and source['slug']==SLUG and
            read(dest/'PREFLIGHT.json')['digest']==source['preflight_sha256'], 'C1 preflight drift')
    schema = read(dest/'SCHEMA.json')['schema']
    require(schema['channel']=={'1':'voice only','2':'face only','3':'audiovisual'}, 'Wrong rating channel')
    raw = dest/'raw'
    pins = read(dest/'MANIFEST.json')['files']
    require(len(pins)==5 and {validate(row,raw) for row in pins}==
            {raw/name for name in ('AudioWAV.zip','WAV_MANIFEST.jsonl',*schema['tables'])}, 'C1 file list')
    with (raw/'WAV_MANIFEST.jsonl').open(encoding='utf8') as stream:
        members = [json.loads(line) for line in stream]
    expected = {row['member']:row for row in members}
    require(len(members)==len(expected)==len({r['sha256'] for r in members})==cl['clips']==7404,
            'Duplicate or missing clip')
    # Read the archive sequentially from the share, then validate each member in memory.
    with ZipFile(BytesIO((raw/'AudioWAV.zip').read_bytes())) as audio:
        require(len(audio.namelist())==len(expected) and set(audio.namelist())==set(expected), 'C1 inventory')
        for name, row in expected.items():
            require(name=='AudioWAV/'+Path(name).stem+'.wav' and len(Path(name).stem.split('_'))==4,
                    'Unexpected WAV key')
            buf = audio.read(name)
            require(len(buf)==row['bytes'] and sha256(buf).hexdigest()==row['sha256'], 'C1 member drift')
            with wave.open(BytesIO(buf),'rb') as f:
                require(f.getnchannels()==row['channels']==1 and f.getsampwidth()==2 and
                        row['sample_type']=='int16' and f.getframerate()==row['rate']==16000 and
                        f.getnframes()==row['frames']>0 and f.getcomptype()=='NONE' and
                        len(f.readframes(f.getnframes()))==2*row['frames'], 'Incorrect PCM header or payload')
    clips = {Path(member).stem for member in expected}
    require(len({v.split('_')[0] for v in clips})==cl['actors']==91, 'Incorrect actor grouping')

    def keys(table, columns):
        path = raw/table
        require(pd.read_csv(path,nrows=0).columns.tolist()==schema['tables'][table], 'C1 columns')
        q = pd.read_csv(path,usecols=columns,dtype=str)
        require(set(columns)==set(q.columns) and q.notna().all().all(), 'Missing C1 key')
        return q

    require(Counter(keys('summaryTable.csv',['FileName']).FileName)=={k:1 for k in clips}, 'Clip summary')
    require(Counter(keys('tabulatedVotes.csv',['fileName']).fileName)=={k:3 for k in clips}, 'Vote coverage')
    ids = ['localid','sessionNums']
    df = keys('finishedResponses.csv',[*ids,'pos','clipName','queryType'])
    require(len(df)==cl['response_rows']==218565 and df.localid.nunique()==cl['raters']==2443 and
            set(df.clipName)==clips and set(df.queryType)==set(schema['channel']) and
            df.groupby('clipName').queryType.nunique().eq(3).all(), 'Channel coverage')
    df['pos'] = df.pos.astype(int)
    require(not df.duplicated([*ids,'pos']).any() and df.groupby(ids).pos.diff().dropna().gt(0).all()
            and cl['position_collisions']==cl['position_reversals']==0, 'Response log order')
    result = dict(unit='W17-DERIVE-cremad', trigger='C1', stage='after companions', source=REV,
                  operator=filehash(Path(__file__)), entry=entry['manifest']['sha256'],
                  receipt=entry['receipt']['sha256'], terms=filehash(dest/'REPORTING_R48.md'),
                  clips=len(clips), omitted=7442-len(clips), actors=91, rater_tokens=2443, responses=len(df),
                  channels=3, condition='local only, paired subset, clip association only, no absolute clock')
    target = w.STATE/'C1-projection.json'
    if not target.exists():
        freeze(target,result)
    require(read(target)==result,'Projection changed. Recheck the earlier C1 record.')
    print('C1 verified',result['clips'],result['actors'],result['rater_tokens'],result['responses'])


if __name__=='__main__':
    try:
        check()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),cpu_seconds=time.process_time(),kind='R47 C1 input verification'))
