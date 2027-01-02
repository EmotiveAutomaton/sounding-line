"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import hashlib
from . import week20_chess as c
from .week20_source import path, read, need, completed, tick, controls
FILES=c.FILES+['week20_chess.py']
PEAK=1
HUMAN=False
def review(args):
    need(completed('coarse01')['eligible'],'Blocked form')
    return c.review(args)
def fixture():
    return c.fixture() and controls()
def execute(d,rec):
    ref=read(c.PREV/'chess-clocks/REVIEW.json')['parameters']['source']
    h=hashlib.sha256();n=0
    with path(ref['path']).open('rb',buffering=1<<23) as f:
        while b:=f.read(1<<23):
            h.update(b);n+=len(b)
            if n%(1<<29)==0:tick(d,'compressed bytes',n)
    need(n==ref['bytes'] and h.hexdigest()==rec['parameters']['pgn'],'Month changed')
    return dict(human_fold=False,release=False,bytes=n,sha256=h.hexdigest())
