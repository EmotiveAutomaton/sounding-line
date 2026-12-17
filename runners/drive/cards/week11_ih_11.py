"""AQ11. A responder trial is indexed by participant and integer trial number."""
from pathlib import Path
import pandas as pd
from runners.stage14.common import filehash
from . import week11_open_sources as src
from .week11_ih import design_for, complete, check, fraction, SHEET


def design(unit):
    pins=src.ugm_inputs()
    srcdir=next(iter(pins)).parents[1]
    for f in [srcdir/'SOURCE.json',srcdir/'SCHEMA.json',srcdir/'REPORTING_R48.md',
              SHEET.parents[1]/'week7/UGM1_RESPONDER_BINDING.md']:
        pins[f]=filehash(f)
    return design_for(unit,11,'Public ultimatum game, Study 1, held trial CSV',pins,modules=[src])


def bind(f):
    if f[['role','sub','trial']].isna().any().any() or f.duplicated(['sub','trial']).any():
        raise ValueError('Ambiguous responder trial')
    if not f.role.isin(['self','other']).all() or f.groupby('sub').role.nunique().max()!=1:
        raise ValueError('Unknown or conflicting role')
    a=f.loc[f.role.eq('self')].sort_values(['sub','trial'])
    g=a.groupby('sub',sort=False)
    trial_count=g.size()
    out=dict(people_by_role=f.groupby('role')['sub'].nunique().to_dict(), trials=len(a),
             adjacent=int(g.trial.diff().eq(1).sum()),trials_per_responder=trial_count.value_counts().sort_index().to_dict(),
             responders=len(trial_count), records=len(f))
    if 'partnerName' in a:
        # Equality of labels is a coverage check only. Discard labels at source.
        n=g.partnerName.nunique()
        out['people_distinct_labels_every_trial']=int(n.eq(trial_count).sum())
        out['missing_labels']=int(a.partnerName.isna().sum())
        out['adjacent_same_label']=int((g.trial.diff().eq(1)&a.partnerName.eq(g.partnerName.shift())).sum())
    if 'choice' in a:
        choice=a.choice.dropna()
        if not choice.isin([0,1]).all():
            raise ValueError('Unrecognized choice levels')
        out.update(choices=len(choice),refusals=int(choice.eq(1).sum()),refusal_share=fraction(choice.eq(1).sum(),len(choice)))
    out['rating_scales']={c:dict(answers=int(a[c].count()),minimum=a[c].min(),maximum=a[c].max(),distinct=a[c].nunique())
                          for c in ['EP_X1','EP_Y1','feedback_X1','feedback_Y1'] if c in a}
    return out


def fixture():
    f=pd.DataFrame(dict(sub=[1,1,1,2,3],role=['self']*4+['other'],trial=[2,1,4,1,1],
                        partnerName=['b','a','a','c','d'],choice=[1,0,None,0,1]))
    a=bind(f)
    assert a['adjacent']==1 and a['refusal_share']==1/3 and a['people_distinct_labels_every_trial']==1
    assert a['trials_per_responder']=={1:1,3:1} and a['responders']==2
    return {'gap':True,'roles':True,'repeated_label':True,'missing_choice':True}


def run(unit,d,mode):
    path=next(iter(src.ugm_inputs()))
    columns=list(pd.read_csv(path,nrows=0).columns)
    allowed=['role','sub','trial','partnerName','choice','EP_X1','EP_Y1','feedback_X1','feedback_Y1']
    f=pd.read_csv(path,usecols=[c for c in allowed if c in columns])
    out=bind(f)
    assert sum(n*v for n,v in out['trials_per_responder'].items())==out['trials']
    assert set(p.name for p in path.parent.iterdir() if p.is_file())=={path.name,'README.md'}
    complete(d,unit,dict(**out,columns=columns,tables=[path.name]))
