"""AQ8. Count adjacent complete meetings before any comparison. Check annual activity fields."""
import csv
import hashlib
import io
from zipfile import ZipFile
import pandas as pd
from . import week11_topup_survey as s
from .week11_ih import design_for, complete, check, fraction

RATINGS='attr sinc intel fun amb shar like prob dec'.split()
CLOCK='order round wave position'.split()


def design(unit):
    pins=s.pins('T71-bind')
    spec,manifest,docs=s.atus.sources()
    for entry in spec.values():
        path=entry['act'][0]
        pins[path]=manifest[path]
    for p in docs:
        pins[p]=s.filehash(p)
    return design_for(unit,8,'Keyed Columbia meeting records and four annual Basic Activity headers',
                      pins,cap=300,peak=1,modules=[s,s.atus,s.dating])


def source_header(raw):
    # Preserve quoted fields while accepting CR, LF and CRLF record separators.
    with io.TextIOWrapper(io.BytesIO(raw),encoding='latin1',newline='') as handle:
        return next(csv.reader(handle))


def counts(f):
    held=[k for k in RATINGS if k in f]
    answer=f.dec.dropna() if 'dec' in f else pd.Series(dtype=float)
    if not answer.isin([0,1]).all():
        raise ValueError('Invalid decision code')
    out=dict(held_ratings=held,held_clock=[k for k in CLOCK if k in f],meetings=len(f),
             yes=int(answer.eq(1).sum()),answered=len(answer),yes_share=fraction(answer.eq(1).sum(),len(answer)))
    if not {'iid','order'}<=set(f) or not held:
        return out
    keys=['iid']+(['wave'] if 'wave' in f else [])
    x=f.dropna(subset=keys+['order']).sort_values(keys+['order'])
    dup=x.duplicated(keys+['order'],keep=False)
    ok=x[held].notna().all(axis=1)&~dup
    adj=x[keys].eq(x[keys].shift()).all(axis=1)&x.order.diff().eq(1)
    keep=adj&ok&ok.shift(fill_value=False)
    return dict(**out,raters=x.iid.nunique(),ambiguous_rows=int(dup.sum()),missing_keys=len(f)-len(x),
                adjacent_pairs=int(keep.sum()),raters_with_pairs=x.loc[keep,'iid'].nunique())


def fixture():
    for eol in (b'\r',b'\n',b'\r\n'):
        data=eol.join((b'iid,wave,order,dec,"other,field"',b'1,1,1,1,a',b'1,1,2,0,b'))
        assert source_header(data)==['iid','wave','order','dec','other,field']
        assert counts(pd.read_csv(io.BytesIO(data),usecols=['iid','wave','order','dec']))['adjacent_pairs']==1
    f=pd.DataFrame(dict(iid=[1]*5+[2,2],wave=[1]*5+[1,2],order=[2,1,3,4,6,1,2],
                        dec=[0,1,1,1,0,1,1],attr=[1,4,None,3,2,4,1]))
    c=counts(f)
    assert c['adjacent_pairs']==1 and c['raters_with_pairs']==1 and c['yes_share']==5/7
    assert counts(pd.concat([f,f.iloc[[1]]],ignore_index=True))['adjacent_pairs']==0
    return dict(gaps=True,all_ratings=True,duplicate_order=True,wave=True,three_newlines=True,quoted_comma=True)


def run(unit,d,mode):
    _,path,rec=s.dating.source()
    with ZipFile(path) as z:
        raw=z.read(rec['csv_member'])
        key=z.read(rec['codebook_member']).decode('latin1')
    if hashlib.sha256(raw).hexdigest()!=rec['csv_sha256']:
        raise ValueError('Keyed source changed')
    header=source_header(raw)
    keep=[c for c in ['iid',*RATINGS,*CLOCK] if c in header]
    if any(header.count(c)!=1 for c in keep):
        raise ValueError('Ambiguous required column')
    f=pd.read_csv(io.BytesIO(raw),encoding='latin1',usecols=keep)
    info=counts(f)
    info['columns']=header
    info['order_key_verified']='the number of date that night when met partner' in key
    info['random_term_present']='random' in key.lower()
    activity={}
    for year,entries in s.atus.sources()[0].items():
        path,member=entries['act']
        with ZipFile(path) as z, z.open(member) as h:
            names=next(csv.reader([h.readline().decode('utf-8-sig')]))
        activity[year]=[n for n in names if n in ('TUACTDUR','TUACTDUR24','TUSTOPTIME','TUDURSTOP')]
    complete(d,unit,dict(meetings=info,activity_fields=activity))
