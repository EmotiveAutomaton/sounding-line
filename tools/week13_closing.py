"""Verify the Week 11 handoff before enabling the Week 13 five-worker maximum.

Run manually on the real closing event after filing and checking Week 11.
No timer, activation on import, device claim, process interruption or publication.
"""
import argparse
from datetime import datetime,timezone
from tools import week13_block as q
from tools.week13_return import git
from runners.stage14.common import REPO,read,freeze,filehash,now

def verify(instant,event,table):
    q.w.require(instant>=q.CLOSE and event.is_file(),'Week 11 closing marker not due')
    x=read(event)
    q.w.require(x['scheduled']==q.CLOSE.isoformat() and x['campaign']==q.old.CAMPAIGN,'Incorrect marker')
    q.w.require(table.is_file() and table.stat().st_size>10000,'Week 11 table missing')
    remote=git('ls-remote','origin','refs/heads/main').split()[0]
    q.w.require(remote==git('rev-parse','origin/main')==git('rev-parse','HEAD'),'Verify the published closing commit first')
    rel=table.relative_to(REPO).as_posix()
    blob=git('rev-parse',remote+':'+rel)
    q.w.require(blob==git('hash-object','--path='+rel,rel),'Closing table differs from GitHub')
    return dict(at=now(),sha256=filehash(table),event=filehash(event),commit=remote,blob=blob,
                maximum=5,sheet=q.w.SHEET_HASH)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--clear-closing',action='store_true')
    args=p.parse_args()
    event=q.old.ROOT.parent/'drive-calendar-20261209-week11/CLOSING_TABLE_DUE.json'
    table=REPO/'docs/exchange/WEEK11_CLOSING_TABLE.md'
    if not args.clear_closing:
        print('due',q.CLOSE.isoformat(),'marker',event.exists(),'table',table.exists(),
              'cleared',q.closed(),'worker limit',q.width())
        return
    record=verify(datetime.now(timezone.utc),event,table)
    with q.K.admission_lock(q.R.OLD_SLOTS):
        proof=q.STATE/'closing-cleared.json'
        if q.CTRL.is_file():
            profile=read(q.CTRL)
            q.w.require(profile==dict(at='2026-12-18T22:55:03.9303491+00:00',gear=1,jobs=1,
                affinity_mask=196608,gpu=False,priority='BelowNormal'),'A newer gear instruction takes priority')
            q.w.require(not (q.STATE/'STOP').exists() and not (q.PREV/'STOP').exists(),'Stop in force')
            dest=q.STATE/'gear1-before-closing.json'
            q.w.require(not dest.exists(),'Retain existing gear record')
            if not proof.exists():freeze(proof,record)
            q.w.require(q.closed() and read(proof)['event']==record['event'],'Missing clearance')
            q.CTRL.rename(dest)
        q.w.require(q.closed() and 1<=q.width()<=5,'Invalid shared worker limit')
    print('verified closing table',record['commit'],'active maximum',q.width())

if __name__=='__main__':main()
