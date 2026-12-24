"""Constructed speech streams only. No archive access."""
from collections import Counter
import random

import pytest

from runners.drive.cards import week17_readers as reader, week17_word_clock as clock
from tools import week17_readers as host


@pytest.mark.parametrize("unit",reader.UNITS)
def test_admission(unit):
    assert reader.fixture(unit)["no_outcomes"]


def test_two_clock_algorithms_against_full_scan():
    rng = random.Random(728)
    intervals = [(i,rng.randrange(i,200),i) for i in range(0,160,3)]
    items = [(0,i,(i+rng.randrange(0,35))) for i in range(201)]
    rng.shuffle(items)
    manual = []
    for _,a,b in items:
        hits = [t for left,right,t in intervals if left<=a and right>=b]
        manual.append((0,hits[0]) if len(hits)==1 else (1,None) if hits else (2,None))
    assert manual==list(clock.links(intervals,items))==list(clock.crosscheck(intervals,items))


def group():
    sides = dict(side_id=list(range(48)), conversation_id=[str(i//2) for i in range(48)],
                 user_id=list(map(str,range(48))),channel=[0,1]*24,channel_position=[1,0]*24)
    turns = dict(side_id=list(range(48)),turn_id=[0,1]*24,row_index=[0,1]*24,
                 start_ms=[0]*48,stop_ms=[100]*48)
    words = dict(side_id=list(range(48)),item_index=[0]*48,kind=[0]*48,marker=[0]*48,
                 turn_id=[0,1]*24,link=[0]*48,start_ms=[1]*48,stop_ms=[100]*48)
    return sides,turns,words


@pytest.mark.parametrize("table,field",[(0,"channel"),(0,"user_id"),(1,"row_index"),
                                         (2,"turn_id"),(2,"item_index"),(2,"link"),(2,"stop_ms")])
def test_clock_rejects_unobserved_links(table,field):
    data = group()
    clock.check_group(*data,set(),set())
    seq = data[table][field]
    seq[0] = seq[1] if seq[0]!=seq[1] else seq[0]+1
    with pytest.raises(ValueError):
        clock.check_group(*data,set(),set())


def test_missing_tie_interruption_and_punctuation_break_stream():
    xml = (b'<words><w starttime="0" endtime="1">a</w><noise/>'
           b'<w starttime="1" endtime="1.25">um</w><w starttime="1.25" endtime="2">b</w>'
           b'<w starttime="1.8" endtime="2.2">c</w><w starttime="4" endtime="4">bad</w>'
           b'<w punc="true">.</w><w starttime="4" endtime="5">d</w></words>')
    for second in (False,True):
        n = Counter()
        assert not list(reader.opportunities(reader.tokens(xml,second),n))
        assert n["overlap"]==n["invalid"]==n["boundary"]==n["punctuation"]==1


def test_lexical_roles():
    row = dict(root="A",user="p",meta=dict(is_answer=False,speakertype="host"))
    assert reader.eligible(row,"tennis") is reader.eligible(row,"iq2") is None
    row["meta"].update(is_answer=True,speakertype="against")
    assert reader.eligible(row,"tennis")==reader.eligible(row,"iq2")==("A","p")
    assert reader.eligible(dict(conversation_id="call",speaker="person"),"switchboard")==("call","person")


def test_empty_release():
    u = reader.PREFIX+"clock"
    x = dict(unit=u, rows=[dict(reader="clock",matched=True,bytes_reserved=100)],sample=1,release=False)
    host.validate_rows(u,x)
    x["rows"][0]["extra"] = "bad"
    with pytest.raises(ValueError):
        host.validate_rows(u,x)
    x["rows"][0] = dict(reader="clock",matched=True,bytes_reserved=1_000_000_001)
    with pytest.raises(ValueError):
        host.validate_rows(u,x)
