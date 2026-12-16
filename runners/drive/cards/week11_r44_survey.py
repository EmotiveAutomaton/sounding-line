"""Round 44. Companion codes at episode level and interests at rater level."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import io

import pandas as pd
from runners.stage14.common import read, filehash
from . import week11_topup_survey as s, week11_r44_clock as clock

SOURCE = 'BLS ATUS Activity, Who and Well-Being or Columbia Speed Dating sign-up ratings'
INTERESTS = 'sports tvsports exercise dining museums art hiking gaming clubbing reading tv theater movies concerts music shopping yoga'.split()
CODES = {'company':[20,21,24,25,51,53,54], 'alone':[18,19],
         'skilled':['05','06','0203','0204','0205','0207','0208'],
         'television':['120303'], 'body':['11','1301','010301','0804']}


def classify(who):
    named = {int(v) for v in who if v >= 18 and v != 95}
    if not named or (named.intersection(CODES['alone']) and named.difference(CODES['alone'])):
        return None, None
    return int(bool(named.intersection(CODES['company']))), int(named.issubset(CODES['alone']))


def pins(unit):
    if classify([18,54]) != (None,None) or classify([53,22]) != (1,0) or classify([-1]) != (None,None):
        raise ValueError('Ambiguous company')
    if len(set(INTERESTS)) != 17 or classify([26]) != (0,0):
        raise ValueError('Reviewed whitelist')
    files = s.pins('T31-bind' if unit.startswith('U31') else 'T71-bind')
    if unit.startswith('U31'):
        root = Path(read(s.atus.SOURCE)['root'])
        who = root/'_handoffs/repo-requests/DC-20261215-R44/U31/TUWHO_CODE_LABELS.json'
        files[who]='d7adb66cd14fe6afa0b79f6e7b41769d941aaafaee0c0a967b4815474c55fba0'
        files[root/'open/atus-activity-lexicons/ACTIVITY_TITLES.json']='c3becc05eb8ec57e2494887334fe242752e8922b8d6866c0dd9ee2b660de4851'
        labels = read(who)['annual']
        for year in s.atus.YEARS:
            if not all(str(c) in labels[str(year)]['who_labels'] for c in CODES['company']+CODES['alone']):
                raise ValueError('Incomplete activity dictionary')
    for mod in (s,clock):
        files[Path(mod.__file__)]=filehash(Path(mod.__file__))
    return files


def episodes():
    f = s.episodes()
    annual = []
    for year,spec in s.atus.sources()[0].items():
        w = s.atus.read_source(spec['who'],[*s.atus.KEYS,'TUWHO_CODE'])
        by = w.groupby(s.atus.KEYS).TUWHO_CODE.agg(classify)
        x = pd.DataFrame(by.tolist(),index=by.index,columns=['company','alone']).reset_index()
        annual.append(x.assign(year=year))
    f = f.merge(pd.concat(annual),on=['year',*s.atus.KEYS],how='left',validate='one_to_one')
    codes = f.TRCODE.astype(int).astype(str).str.zfill(6)
    for c in ('skilled','television','body'):
        f[c]=codes.str.startswith(tuple(CODES[c])).astype(int)
    return f


def interests():
    _,p,meta=s.dating.source()
    with ZipFile(p) as z:
        raw=z.read(meta['csv_member'])
    if hashlib.sha256(raw).hexdigest()!=meta['csv_sha256']:
        raise ValueError('Wrong Columbia member')
    f=pd.read_csv(io.BytesIO(raw),encoding='latin1',usecols=lambda c:c in ['iid','pid',*INTERESTS])
    f=f.dropna(subset=['iid','pid'])
    counts=f.groupby('iid').pid.nunique()
    fields={}
    for c in INTERESTS:
        if c in f:
            group=f.groupby('iid')[c]
            fields[c]=dict(raters=int(group.count().gt(0).sum()),varying=int(group.nunique().gt(1).sum()))
    return dict(decision='fields bound' if len(fields)==17 and all(t['raters'] for t in fields.values()) else 'incomplete',
                cells=dict(interests=fields,raters=len(counts),dates=counts.quantile([0,.25,.5,.75,1]).tolist()),
                limit='Counts use distinct keyed partners. Interest ratings are proxies. No real trait contrast was read.')


def bind(unit,directory):
    if unit=='U14b-bind':
        return interests()
    f=episodes()
    kinds={}
    for key in CODES:
        x=f[key]
        kinds[key]=dict(episodes=int(x.eq(1).sum()),people=int(f.loc[x.eq(1),'person'].nunique()),
                        contrast=int(x.groupby(f.person).nunique().eq(2).sum()),share=float(x.mean()),
                        eligible=int(x.count()))
    return dict(decision='five kinds bound',cells=dict(people=f.person.nunique(),episodes=len(f),kinds=kinds,codes=CODES,
                within={k:clock.within(f.WUHAPPY,f[k],f.person) for k in s.SCALES[2:]}),
                limit='Unknown or conflicting companions are missing. Code 26 lacks adult status. The earlier corrected activity weights select eligible episodes. Contrasts describe the rated sample.')
