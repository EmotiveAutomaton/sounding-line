"""Keep original answered positions and each named item's own response branch."""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week9_r40_diaries as diary, week9_r40 as common


def parse(unit):
    if not unit.endswith('-all-prompts') or unit.split('-')[1] not in ('0056','0057'):
        raise ValueError('Unregistered full-clock replacement')
    return unit.removesuffix('-all-prompts')


def design(card,unit):
    original=parse(unit)
    info=diary.design(card,original)
    return info|{'inputs':[*info['inputs'],Path(__file__)]}


def prepare(raw, fields, bounds):
    clean=raw[['id',*fields]].copy()
    clean['ordinal']=pd.to_numeric(raw.day,errors='coerce')
    for field in fields:
        values=pd.to_numeric(clean[field],errors='coerce')
        clean[field]=values.where(values.between(*bounds))
    return diary.valid_clock(clean,raw[list(diary.clocks.CLOCKS)])


def fixture():
    cols={'id':['a']*3,'day':[1]*3,'int_sad':[2,np.nan,4], 'fun':[np.nan,6,np.nan]}
    times=['2020-01-01T08:00:00Z','2020-01-01T09:00:00Z','2020-01-01T10:00:00Z']
    raw=pd.DataFrame(cols|{'created_esm':times,'ended_esm':times})
    got=prepare(raw,['int_sad','fun'],(1,6))
    assert got.dropna(subset=['int_sad']).prompt_order.tolist()==[0,2]
    assert got.fun.notna().sum()==1 and got[['int_sad','fun']].dropna().empty
    return dict(diary.fixture(),intervening_prompt_preserved=True,disjoint_item_branches_preserved=True)


def run(card,unit,directory,mode):
    original=parse(unit)
    member=diary.roster(card,original)
    fields=diary.fields(card,member)
    table=diary.items.binding(member,fields)[0]
    raw=pd.read_csv(table,sep='\t',usecols=[*diary.clocks.CLOCKS,*fields],dtype={'id':str})
    frame=prepare(raw,fields,diary.items.BOUNDS[member])
    counts=dict(member=member,people=frame.id.nunique(),occasions=len(frame),
                person_days=len(frame[['id','ordinal']].drop_duplicates()),
                usable_by_item={k:int(frame[k].notna().sum()) for k in fields})
    common.finish(directory,counts,fixture(),diary.readings(card,original,member,frame))

