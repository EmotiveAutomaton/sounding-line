"""Round 42 source adapter. DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2 and 3. Gates, null/alternative/direction: An undocumented field falsely raises support if admitted by name. Under the null,
an absent item or unqualified category yields no fit. Under the alternative the provider
defines the item, its administration and its scale, and distinct respondents contribute.
Failure direction: wrongly treating fear as stress yields a false positive for stress-item availability. Including skipped answers inflates occasion support. Verdict bands per arm, exhaustive: bound, absent, or unresolved.
A binding describes the design and issues no scientific verdict.
"""
from pathlib import Path
import pandas as pd,numpy as np
from . import week11_bindings_clock as b, week7_answered_v1 as clocks
from . import week11_rge1_clock2 as previous
from runners.stage14.common import atomic,read,filehash
UNIT="RGE1-bind-answered-h1"
def design(u):
    if u!=UNIT:return previous.design(u)
    q=b.design("RGE1-bind");q["inputs"] += [Path(b.__file__),Path(clocks.__file__),Path(previous.__file__)]
    return q
def fixture():
    x=pd.DataFrame(dict(id=["a"]*3,day=[1,1,2],beep=[2,1,1],ang=[2.,1.,2.],sad=[2.,1.,2.],res=[1.,1.,2.],con=[None,2,1]))
    s,p,_=b.pairs(x,["ang","sad","res","con"]);assert not p.any()
    assert fraction(s.ang[p],1) is None
    x.con=2.;s,p,e=b.pairs(x,["ang","sad","res","con"],x.ang.gt(1));assert p.sum()==2 and e.sum()==1
    return dict(empty_support_remains_undefined=True,ordered_pairs_checked=True,predecessor_clock_frozen=True)
def fraction(s,k):return float(s.eq(k).mean()) if len(s) else None
def run(u,d,mode):
    if u!=UNIT:return previous.run(u,d,mode)
    if mode!="execute":raise ValueError(mode)
    out=dict(unit=u,source_class="P",diaries={},clock_audit={},decision="Interactions are ordered by the previously verified answered-prompt clock. The 0056 source supports only its partial descriptive table.")
    for k in ("0057","0056"):
        more=["comfort","int_excluded"] if k=="0057" else []
        fields=["int_angry","int_sad","status_admired","status_respected","status_criticised",*more]
        if not all(z in " ".join(b.pages(k)) for z in fields):raise ValueError("Unbound interaction field")
        f=b.get(k,[*clocks.CLOCKS,"interaction",*fields]);order,audit=clocks.chronology(f[list(clocks.CLOCKS)],include_validity=True)
        f=f.loc[order.index[order.valid_clock]].copy()
        f["beep"]=f.groupby(["id","day"],sort=False).cumcount()+1
        out["clock_audit"][k]=dict(source="Week 7 answered-prompt clock as used by SET10 and INV4",input_rows=audit["reports"],excluded_people=audit["clock_excluded_people"],people_with_clock=int(f.id.nunique()))
        f=f[f.interaction.eq(1)].copy()
        f["respect"]=(f.status_respected+f.status_admired)/2;cols=["int_angry","int_sad","respect"]
        conn="No connection measure; partial descriptive table only"
        if more:
            conn="comfort" if f.comfort.notna().any() else "7 minus int_excluded"
            f["connection"]=f.comfort if conn=="comfort" else 7-f.int_excluded
            cols+=["connection"]
        fr,p,e=b.pairs(f,cols,f.int_angry.gt(1)&f.status_criticised.gt(1))
        out["diaries"][k]=dict(people=int(f.id.nunique()),rows=len(f),pairs=int(p.sum()),episode_pairs=int(e.sum()),pairs_people=int(fr.id[p].nunique()),episode_people=int(fr.id[e].nunique()),connection=conn,anger_at_floor=fraction(fr.loc[p,"int_angry"],1),respect_at_ceiling=fraction(fr.respect.shift(-1)[p],6),item_support={c:b.support(f[c],f.id) for c in fields})
    for k,an,sa in [("0062","angry_daily","sad_daily"),("0072","parent_angry","parent_sad")]:
        cols=[an,sa,"unappreciated","connected"];f=b.get(k,["id","day",*cols]);f,a=b.usable_clock(f,False);out["clock_audit"][k]=a
        day=f.groupby(["id","day"],as_index=False)[cols].mean().dropna(subset=cols);day["beep"]=1
        fr,p,_=b.pairs(day,cols)
        out["diaries"][k]=dict(people=int(day.id.nunique()),complete_person_days=len(day),consecutive_pairs=int(p.sum()),paired_people=int(fr.id[p].nunique()),item_support={c:b.support(f[c],f.id) for c in cols})
    atomic(d/"execute_SUMMARY.json",out)
def check(u,d):return b.check(u,d)
