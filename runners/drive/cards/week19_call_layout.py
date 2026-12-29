"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Workstation support check. No waveform, utterance or survey outcome in output."""
from pathlib import PurePosixPath
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from collections import defaultdict, Counter
import numpy as np
import csv
from .week19_run import R,STAGE,need,freeze,atomic,now,read,sha
from .week19_bind import one,path
from .week19_cal import dependency
PEAK=3
HUMAN=False
FILES=['week19_bind.py','week19_run.py','week19_cal.py','week19_kernel.py']
MRT='_registry/evidence/DC-20261122-01/ICSI_original_transcripts.zip'
OLD=STAGE.parent/'raw/drive-week17-20261223'
CLOCK={'clock':'bac7650e713551f446d36fedf34789de9787b158ee1abf8ee7dbd5ed37afd4f8',
       'channel':'b4cb4592db186653fb27bf51e3737cf8ecc43a6eb14095c58aec8735af71be2a'}
from . import week19_rooms as prior
from .week19_rooms import graph,fixture,pulse,finish
FILES=FILES+['week19_rooms.py']
def review(args):
    need(args==['candor'],'Scope')
    return dict(**prior.review(args),retry='Nested transcript folder, root survey and voice')
def candor(d):
    import pyarrow.parquet as pq
    rooms=defaultdict(set)
    with pq.ParquetFile(one('ac'))as f:
        need(set(['f0','onset_strength','jitter','shimmer','log_energy','timedelta'])<=set(f.schema_arrow.names),'Voice columns')
        for batch in f.iter_batches(columns=['conversation_id','user_id'],use_threads=False):
            for k,v in zip(*[a.to_pylist()for a in batch.columns]):rooms[k].add(v)
    need(len(rooms)==1656 and all(len(v)==2 for v in rooms.values()),'Side coverage')
    g=graph(rooms)
    counts={};tags=set()
    def head(f,name):
        return set(next(csv.reader([f.open(name).readline().decode('utf-8-sig')])))
    with ZipFile(one('candor'))as f:
        for n in f.namelist():
            if not n.endswith('/transcript_backbiter.csv'):continue
            need(n.endswith('/transcription/transcript_backbiter.csv'),'Transcript location')
            folder=n.rsplit('/',2)[0]
            m=folder.split('/')[-1]
            need(m in rooms and m not in counts,'Cross-modal identity')
            h=head(f,n);v=head(f,folder+'/audio_video_features.csv');q=head(f,folder+'/survey.csv')
            need({'start','stop','speaker','backchannel','overlap','turn_id','questions'}<=h and
                 {'prob_face_happiness','prob_face_contempt','smile','spectral_flatness','prob_face_fear'}<=v and
                 {'BFNE_score','shared_reality','i_think_your_status','i_think_my_status','i_am_playful'}<=q,'Span schema')
            tags.update(x for x in h|v if 'laugh' in x.lower())
            # Read timing columns only. Do not infer a laugh from affect or a survey item.
            import pyarrow.csv as pc
            with f.open(n)as stream:
                t=pc.read_csv(stream,read_options=pc.ReadOptions(use_threads=False),
                    convert_options=pc.ConvertOptions(include_columns=['start','stop']))
            a,b=[np.asarray(col,dtype=float)for col in t.columns]
            counts[m]=int(((a>=0)&(b>a)&np.isfinite(b)).sum())
            if len(counts)%50==0:pulse(d,'candor',len(counts))
    need(set(counts)==set(rooms),'Call coverage')
    return finish(d,g,counts,dict(timed_laugh_fields=len(tags),turns_only=True,
                   permitted_survey_columns=True,subsecond_marker_verified=False))
def execute(d,rec):
    return candor(d)
