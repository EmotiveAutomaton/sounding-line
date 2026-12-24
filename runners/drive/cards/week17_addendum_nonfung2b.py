"""LE. Unconditional four-way replay and source eligibility check.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from pathlib import Path
import json
from zipfile import ZipFile
import numpy as np
from runners.stage14.common import REPO,filehash,read
from .week15 import require
from . import week17_addendum_io as io

w=io.w
INBOX=io.b.ROOT.parent/'_handoffs/repo-requests/DC-20261223-W17-2B'
STORE=REPO/'corpora/store/external'
CHESS=STORE/'week5_chess'
WIKI=STORE/'convokit_wiki_corpus'
MONTHS=['2017-05','2017-06']
CAL='NONFUNG-2b-cal'


def inputs(u):
    io.nulls()
    delivery=read(INBOX/'READY.json')
    require(delivery['unit']==u and delivery['status']=='negative' and delivery['ready'] is False
            and delivery['metadata_review_complete'] and delivery['lichess']['qualified'] is False
            and delivery['wiki_corpus']['archive']['sha256']==read(WIKI/'SOURCE.json')['archive']['sha256'],
            'Reassess behavioral dependencies')
    pins=[]
    for row in delivery['evidence']:
        path=INBOX/Path(row['path']).name
        require(path.relative_to(io.b.ROOT.parent).as_posix()==row['path'] and filehash(path)==row['sha256']
                and row['bytes']==path.stat().st_size,'Evidence mismatch')
        pins.append(path)
    return [*pins,Path(io.__file__),io.NOTE,CHESS/'SOURCE.json',CHESS/'sha256sums.txt',
            WIKI/'SOURCE.json',WIKI/'page.html',WIKI/'wiki-corpus.zip',
            *[INBOX/s for s in ['READY.json','EVIDENCE.json','PGN_SCHEMA_SCAN.py']],
            *[INBOX/('PGN_'+m+'.json') for m in MONTHS]]


def classify(end,next_start,blunder,observable):
    """Unconditional partition. A missing end cannot become a stop."""
    require(np.isfinite(end).all() and (observable>=end+600).all(),'Right censorship or unknown end')
    dt=next_start-end
    require(not (dt<0).any() and np.isfinite(blunder[dt<60]).all(),'Ordering or unavailable fast-game state')
    outcome=np.select([~np.isfinite(dt)|(dt>=600),dt>=60,blunder==1],[0,3,2],default=1)
    matrix=np.eye(4,dtype=int)[outcome]
    require(np.all(matrix.sum(axis=1)==1) and len(matrix)==len(end),'Missing outcomes')
    return matrix


def joint(x,block,player,controls,actions):
    """Within player and loss block, fit all four outcome indicators on the same origins."""
    require(len(x)==len(actions) and np.all(actions.sum(1)==1),'Origin mismatch')
    z=np.column_stack([x,controls,actions]).astype(float)
    _,g=np.unique(block,return_inverse=True)
    mean=np.zeros((g.max()+1,z.shape[1]))
    np.add.at(mean,g,z)
    z-=mean[g]/np.bincount(g)[g,None]
    C=z[:,1:-4]
    f=z[:,0]-C@np.linalg.lstsq(C,z[:,0],rcond=None)[0]
    _,p=np.unique(player,return_inverse=True)
    totals=np.column_stack([np.bincount(p,f*v) for v in z[:,-4:].T])
    denom=np.bincount(p,f*f)
    require(len(denom)>=11 and denom.sum()>0,'No within-player support')
    require(abs(totals.sum())<1.e-6,'Broken multinomial constraint')
    return totals.sum(0)/denom.sum()


def fixture(u):
    term=np.zeros(8)
    start=np.array([np.nan,600,0,59,59,12,60,599.9])
    blunder=np.array([np.nan,0,0,0,1,1,0,1])
    outcome=classify(term,start,blunder,np.full(8,600))
    require(outcome.argmax(1).tolist()==[0,0,1,1,2,2,3,3],'Fast or stop boundary')
    try:
        classify(term+np.nan,start,blunder,np.full(8,600))
    except (AssertionError,RuntimeError,ValueError):
        pass
    else:
        raise ValueError('Unknown endpoint passed')
    person=np.repeat(np.arange(16),8)
    effect=joint(np.tile([0,0,1,1,1,1,0,0],16),person,person,np.zeros(len(person)),np.tile(outcome,(16,1)))
    require(np.allclose(effect,[-.5,.5,.5,-.5]),'Selection or wrong denominator')
    return dict(groups=16,eligible=128,all_actions=4,missing_refused=True)


def month(m):
    dossier=read(INBOX/('PGN_'+m+'.json'))
    stamp=read(CHESS/'SOURCE.json')
    spec=stamp['sources'][m]
    path=CHESS/('lichess_db_standard_rated_'+m+'.pgn.zst')
    require(dossier['release']==m and filehash(CHESS/'sha256sums.txt')==stamp['checksum_listing_sha256']
            and dossier['scanner_sha256']==filehash(INBOX/'PGN_SCHEMA_SCAN.py')
            and dossier['verified_bytes']==path.stat().st_size==spec['bytes']
            and dossier['sha256']==spec['sha256']==filehash(path)
            and not dossier['unmatched_bracket_lines'] and not dossier['unmatched_directives'],'Incomplete scan')
    fields=set(dossier['header_fields'])
    require({'TimeControl','UTCDate','UTCTime','Termination','WhiteRatingDiff','BlackRatingDiff'}<=fields,'Header drift')
    require(fields<=set('Black BlackElo BlackRatingDiff BlackTitle ECO Event Opening Result Site Termination TimeControl UTCDate UTCTime White WhiteElo WhiteRatingDiff WhiteTitle'.split())
            and set(dossier['directive_names'])<={'clk','eval'},'Review additional timing fields')
    return dict(source=m,status='missing end UTC',headers=len(fields),clock_fields=int('clk' in dossier['directive_names']),
                end_fields=0,parsed_bytes=dossier['uncompressed_bytes_scanned'])


def wiki():
    path=WIKI/'wiki-corpus.zip'
    require(filehash(path)==read(WIKI/'SOURCE.json')['archive']['sha256'],'Wiki source')
    with ZipFile(path) as z:
        schema=json.loads(z.read('wiki-corpus/index.json'))
        require(schema['utterances-index']=={'is-admin':"<class 'bool'>"} and not schema['conversations-index'],'Review wiki tags')
        seen=set()
        meta=set()
        n=0
        with z.open('wiki-corpus/utterances.jsonl') as f:
            for line in f:
                raw=json.loads(line)
                seen.update(raw)
                meta.update(raw.get('meta') or {})
                n+=1
        require(seen=={'id','root','text','user','meta','reply-to','timestamp'} and meta=={'is-admin'},'Review wiki fields')
        docs=json.loads(z.read('wiki-corpus/conversations.json'))
        require(not any(docs.values()),'Review conversation metadata')
    return dict(source='Wikipedia',utterances=n,conversations=len(docs),status='no page key or attack label',
                page_fields=0,attack_fields=0)


def assemble(u,d,token,replay=False):
    io.nulls()
    rows=[io.freeze_result(u,d,token,replay,m,lambda:month(m)) for m in MONTHS]
    rows.append(io.freeze_result(u,d,token,replay,'wiki',wiki))
    tests=read(w.completed(CAL)/'RESULT.json')
    require(tests['decision']['passed'] and tests['decision']['checks']['same_worlds'],'Prior gate')
    return dict(unit=u,rows=rows,sample=len(rows),prior=[t['calls'] for t in tests['rows']],held=True,
                limit='No exact end timestamps. No authenticated cross-page attack labels. No human estimate.')
