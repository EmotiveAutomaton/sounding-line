"""Constructed membership checks only."""
import pytest
from runners.drive.cards import week17_play_support as audit


def test_repeated_contributor_support():
    assert audit.fixture(audit.UNIT)=={'checked':True,'public':False}


def test_nested_differences():
    u=set(range(60))
    masks=[set(range(30)),set(range(5,35))]
    assert all(audit.safe(u,[m]) for m in masks)
    assert not audit.safe(u,masks)
    with pytest.raises(ValueError):
        audit.safe(u,[set(range(61))])


def test_concurrent_and_carry_separate():
    u=set(range(50))
    a,b=set(range(25)),set(range(1,26))
    r=audit.assess('0076',u,[a,a,a,b],[])
    assert r['carry'] and r['attenuation'] and not r['joint']
    assert not audit.assess('0057',u,[a],[b])['carry']


def test_only_eligibility_enters_support():
    k='0075'
    f=audit.SPEC.artificial(k)
    left=audit.main.prepare(k,f)[0]
    right=left.copy()
    right['outcome']=0.0
    assert audit.first(k,0,left)==audit.first(k,0,right)
