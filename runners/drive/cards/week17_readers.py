"""Speech source qualification. No response joins, model fits or release.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null and the alternative, broken
timing can bias contrasts in either direction. Check joins without outcomes.
Verdict bands per arm, exhaustive: accept exact reader agreement for review,
hold malformed inputs or mismatches. No scientific reading.
"""
from collections import Counter
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import math
import re
import unicodedata

from runners.stage14.common import REPO, filehash, freeze, read
from . import week17 as w, week17_bind as bind
from .week15 import digest, require
from . import week17_word_clock as wc
from tools import week17_social_sources as sources

PREFIX = "W17-SOCIAL-1-reader-"
ARMS = {"AMI": ["AMI"], "ICSI": ["ICSI-core"],
        "lexical": ["iq2", "switchboard", "tennis"], "clock": ["clock"]}
UNITS = [PREFIX+s for s in ARMS]
SPEC = w.DESIGN/"SOCIAL_READERS.md"
TESTS = REPO/"tests/test_week17_readers.py"
LAUNCH = REPO/"tools/week17_readers.py"
ROOT = w.STATE/"reader-checks"


def inputs(u):
    files = [SPEC, TESTS, LAUNCH, Path(sources.__file__), Path(bind.__file__), Path(wc.__file__),
             Path(wc.sealed.__file__), ROOT/"custody.json", REPO/"tools/week17_pairs.py"]
    custody = read(ROOT/"custody.json")
    for key in ("structure", "delivery"):
        p = w.STATE/"inspections"/custody[key]["file"]
        require(p.parent==w.STATE/"inspections" and filehash(p)==custody[key]["hash"], "Custody")
        files.append(p)
    return files


def seconds(value, second):
    if value is None:
        return None
    try:
        t = float(value) if second else float(Decimal(value))
        return t if math.isfinite(t) and t>=0 else None
    except (ValueError, OverflowError, InvalidOperation):
        return None


def tokens(data, second):
    """Keep stream barriers. Text used only within this in-memory iterator."""
    if second:
        it = ET.iterparse(BytesIO(data), events=("end",))
        stream = (element for _,element in it)
    else:
        stream = ET.fromstring(data).iter()
    for tag in stream:
        if tag.tag.rsplit("}",1)[-1]!="w":
            # Non-word events, including noises, must break adjacency.
            if len(tag)==0:
                yield None, "boundary"
            continue
        text = unicodedata.normalize("NFKC", tag.text or "").strip().casefold()
        a = seconds(tag.get("starttime"), second)
        b = seconds(tag.get("endtime"), second)
        if tag.get("punc") or not any(c.isalpha() for c in text):
            yield None, "punctuation"
        elif a is None or b is None or b<=a:
            yield None, "invalid"
        else:
            yield (text,a,b), "timed"


def opportunities(items, counts):
    """A gap in transcripts alone does not establish an acoustic silence."""
    prior = before = None
    for item, kind in items:
        counts[kind] += 1
        if item is None:
            prior = before = None
            continue
        word, start, stop = item
        if prior and start < prior[2]:
            counts["overlap"] += 1
            before = prior = None
        if prior and word not in ("um","uh"):
            if prior[0] in ("um","uh"):
                if before and before[0] not in ("um","uh"):
                    yield (before[0],word,prior[0],prior[2]-prior[1])
            else:
                yield (prior[0],word,"gap",start-prior[2])
        before,prior = prior,item


def meeting(path, name, second, ref):
    counts = Counter()
    expected = ref["layouts"][name]
    with ZipFile(path) as archive:
        speakers = sources.speakers(archive,name=="AMI")
        tracks = sorted(m for m in archive.namelist() if m.endswith(".words.xml"))
        linked = set()
        h = sha256()
        for filename in tracks:
            meeting_id,agent = Path(filename).name.split(".")[:2]
            speaker = speakers.get((meeting_id,agent))
            if not speaker:
                counts["unmapped"] += 1
                continue
            linked.add((meeting_id,speaker))
            h.update(digest([meeting_id,speaker,filename]).encode())
            events = tokens(archive.read(filename),second)
            for left,right,marker,gap in opportunities(events,counts):
                counts[marker] += 1
                h.update(repr((left,right,marker,gap)).encode())
        _, layout = sources.voice_graph(linked)
        require(len(tracks)==expected["tracks"] and counts["unmapped"]==expected["unmapped"]
                and all(expected[k]==v for k,v in layout.items()), "Speaker or fold mismatch")
        require(counts["um"] and counts["uh"] and counts["gap"], "Timing unavailable")
        return h.digest(), dict(counts)


def eligible(row, name):
    who = row.get("user",row.get("speaker"))
    if isinstance(who,dict):
        who = who.get("name")
    room = row.get("root",row.get("conversation_id"))
    require(who is not None and room is not None, "Missing key")
    if name=="iq2" and row["meta"]["speakertype"] not in ("for","against"):
        return
    if name=="tennis" and (not row["meta"]["is_answer"] or
                            str(who).upper() in ("QUESTIONER","REPORTER","INTERVIEWER")):
        return
    return str(room),str(who)


def lexical(path,name,second,ref):
    counts = Counter()
    edges = set()
    h = sha256()
    with ZipFile(path) as archive:
        member = sources.canonical(archive,name)
        with archive.open(member) as fh:
            for line in fh:
                counts["records"] += 1
                row = json.loads(line.decode("utf-8") if second else line)
                edge = eligible(row,name)
                if not edge:
                    continue
                require(not isinstance(row.get("timestamp"),(int,float)), "Revisit untimed layout")
                edges.add(edge)
                text = unicodedata.normalize("NFKC",row.get("text") or "").casefold()
                words = (re.findall(r"[^\W_]+",text) if second else
                         [t for t in re.split(r"[\W_]+",text) if t])
                h.update(digest([edge,row["id"],words]).encode())
                counts["um"] += words.count("um")
                counts["uh"] += words.count("uh")
    _, layout = sources.voice_graph(edges)
    expected = ref["layouts"][name]
    require(counts["records"]==expected["records"] and
            all(layout[k]==expected[k] for k in ("people","rooms","connected","link_digest")),
            "Check speaker identities and alias copies")
    require(counts["um"] and counts["uh"], "Missing marker family")
    return h.digest(),dict(counts)


def fixture(u):
    require(u in UNITS,"Unregistered reader")
    example = (b'<track><w starttime="0" endtime="1">a</w><w starttime="1" endtime="1.2">um</w>'
               b'<w starttime="1.3" endtime="2">b</w><w>missing</w>'
               b'<w starttime="3" endtime="4">c</w></track>')
    for second in (False,True):
        stats = Counter()
        stream = list(opportunities(tokens(example,second),stats))
        require(len(stream)==1 and stream[0][:3]==("a","b","um") and stats["invalid"]==1,"Clock break")
    wc.fixture()
    return dict(known_clock=True, missing_break=True, original_channel=True,
                no_outcomes=True, release=False)


def assemble(u,d,token,replay=False):
    custody = read(ROOT/"custody.json")
    ref = read(w.STATE/"inspections"/custody["structure"]["file"])
    require(ref["bound"]==filehash(w.completed("SOCIAL-bind")/"COMPLETE.json") and
            ref["operator"]==filehash(sources.__file__),"Requalify structure")
    arm = u.removeprefix(PREFIX)
    rows = []
    for name in ARMS[arm]:
        if name=="clock":
            receipt = read(w.STATE/"inspections"/custody["delivery"]["file"])
            charge = wc.verify(custody["machine"],receipt)
            row = dict(reader=name,matched=True,bytes_reserved=charge)
        else:
            path = (bind.LOCAL/"week5_laughter"/(name+".zip") if arm!="lexical"
                    else bind.one(name+"-corpus","*.zip"))
            require(filehash(path)==ref["keys"][name],"Source changed")
            check = lexical if arm=="lexical" else meeting
            require(check(path,name,False,ref)==check(path,name,True,ref),"Reader disagreement")
            row = dict(reader=name,matched=True)
        marker = d/("cell-"+name+".json")
        item = dict(review=token,unit=u,check=row)
        if not replay:
            freeze(marker,item)
        require(read(marker)==item,"Different check on replay")
        rows.append(row)
    return dict(unit=u,sample=len(rows),rows=rows,release=False,
                limit="Reader qualification only. No ratings, response joins or scientific estimate.")
