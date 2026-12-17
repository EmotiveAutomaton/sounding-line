"""AQ12 and AQ5 use the exact 1,403 field/occasion keys of the LAT2 census.

DESIGN CHECK. Select coherent ratings by dictionary form before counting.
No association tests. Never union people's counts across forms. Conditional
alternatives and daily blocks do not become columns of one artificial prompt.
"""
from pathlib import Path
import csv
from collections import defaultdict
import re
import pandas as pd
from runners.stage14.common import filehash,read
from . import week11_lat2 as lat, week11_topup_diary as diary
from .week11_ih import design_for, complete, check

TEN='happy afraid sad balanced exhausted cheerful worried lively angry relaxed'
FEEL=' '.join(diary.FEELINGS)
FEEL56=' '.join(x for x in diary.FEELINGS if x not in ['int_excluded','int_lonely'])
# Diary / occasion / prompt type / fields / direct pleasantness and activation axes.
FORMS={
 '0001':['irritable worry nervous nothing_look_forward anhedonia tired angry'],
 '0003':['nervous afraid enthusiastic distressed excited scared upset alert determined inspired',
         'depressed restless_or_fidgety sadness_extreme worried hopeless irritated'],
 '0004':['happy sad','anxious calm enthusiastic'],
 '0010':['cheerful worried fearful sad relaxed'],
 '0014':['well down frightened tense sleepy tired cheerful relaxed'],
 '0015':['pa na'],
 '0022':['well discontent state tense calm placid awake energyless rested'],
 '0023':['felt_overwhelm'],
 '0026':['affect loneliness'],
 '0028':['sad useless'],
 '0033':['energetic enthusiastic content irritable restless worried guilty afraid anhedonia angry hopeless down positive fatigue'],
 '0035':['comfortable stressed depressed calm enthusiastic happy angry'],
 '0037':['angry restless down bored stressed irritable calm happy enthusiastic nervous tired frustrated'],
 '0039':['anhedonia loneliness left_out covid_anxiety'],
 '0040':['affect nervous worrying depressed anhedonia feel_good stressed'],
 '0042':['happy ashamed proud nervous confident hostile sad excited angry relaxed',
         'happy_interaction nervous_interaction sad_interaction excited_interaction angry_interaction relaxed_interaction'],
 '0043':['happy ashamed proud nervous confident hostile sad excited angry relaxed',
         'happy_interaction nervous_interaction sad_interaction excited_interaction angry_interaction relaxed_interaction'],
 '0044':['happy proud content excited relaxed ashamed nervous hostile sad angry'],
 '0049':['stressed valence_mood calmness_mood energy_mood'],
 '0050':['stressed valence_mood calmness_mood energy_mood'],
 '0051':['awake discontent calm without_energy well tense happy stressed'],
 '0053':['anxious guilty depressed confident happy inspired'],
 '0055':['sad anxious angry','sad_daily anxiety_daily anger_daily'],
 '0056':[FEEL56+' int_pleasure int_activity',FEEL56.replace('int_','occup_')+' occup_pleasure occup_activity'],
 '0057':[FEEL+' int_pleasure int_activity',FEEL.replace('int_','occup_')+' occup_pleasure occup_activity'],
 '0060':['sad depressed relaxed enthusiastic tense guilty attentive angry content happy afraid proud excited','tired lonely'],
 '0061':[''],
 '0062':[TEN,' '.join(k+'_daily' for k in TEN.split())],
 '0063':['cheerful satisfied happy insecure anxious down tired energetic satisfied_self inspired'],
 '0064':['afraid ashamed distressed guilty hostile irritable jittery nervous scared upset frightened shaky angry scornful disgusted loathing sad blue downhearted alone lonely active alert attentive determined enthusiastic excited inspired interested proud strong'],
 '0066':['angry friendly happy irritable'],
 '0070':['aroused enthusiastic relaxed satisfied irritable energetic calm cheerful irritated bored nervous sad angry gloomy lifeless insecure fearful happy worried stressed'],
 '0072':[' '.join('parent_'+k for k in TEN.split())],
 '0073':['guilty_emotion embarrassed_emotion ashamed_emotion annoyed_at_self_emotion weak_emotion overwhelming_emotions affect_grid_x affect_grid_y'],
 '0076':['pa energy fidgety','stressed'],
}
# These are direct axes or explicitly named ratings. Generic positive and
# negative adjectives are not evidence that a single bipolar scale was asked.
AXES={
 '0026':('affect',''),'0040':('affect',''),
 '0049':('valence_mood','energy_mood'),'0050':('valence_mood','energy_mood'),
 '0056':('int_pleasure occup_pleasure','int_activity occup_activity'),
 '0057':('int_pleasure occup_pleasure','int_activity occup_activity'),
 '0070':('','aroused'),'0076':('pa','energy')}
COMMENT={
 '0003':'Keep the shorter symptom battery separate from current affect.',
 '0004':'Conditional ratings of happiness and sadness are separate from immediate ratings.',
 '0015':'The two affect totals are summaries, not individual feelings.',
 '0028':'Set aside the item with inconsistent language direction.',
 '0042':'Current ratings and feelings about an interaction are separate.',
 '0043':'Current ratings and feelings about an interaction are separate.',
 '0055':'Momentary and daily ratings are separate.',
 '0056':'Separate interaction and activity forms, including each pair of sliders.',
 '0057':'Separate interaction and activity forms, including each pair of sliders.',
 '0060':'Keep the brief activity checklist separate from graded affect ratings.',
 '0061':'Relationship appraisals only. No qualifying set of feeling items.',
 '0062':'Momentary and daily ratings are separate.',
 '0066':'General feelings only. Event-specific distress requires a separate event.',
 '0072':'Parent self-ratings only. Child ratings describe another person.',
 '0073':'Both affect grid coordinates are held. The dictionary alone does not fix their directions.',
 '0076':'Wanting company is a preference. The life stress question refers to the day.'}


def register():
    if filehash(lat.CROSSWALK)!=lat.CROSSWALK_HASH:
        raise ValueError('LAT2 crosswalk changed')
    cross=read(lat.CROSSWALK)
    if filehash(lat.REGISTER)!=cross['register_sha256']:
        raise ValueError('LAT2 register changed')
    grouped=defaultdict(list)
    with lat.REGISTER.open(encoding='utf-8-sig') as stream:
        for field in csv.DictReader(stream):
            grouped[field['diary']].append((field['provider_field_code'],field['occasion']))
    if set(grouped)!=set(FORMS) or len(grouped)!=35 or sum(map(len,grouped.values()))!=1403:
        raise ValueError('Different LAT2 scope')
    return grouped


def documents(k,keys):
    p=lat.directory(k)/'DOCUMENTED_METADATA.json'
    records=read(p)['features']
    info={}
    for col,when in keys:
        match,=[v for v in records if v['name']==col and v['assessment_type']==when]
        if col in info:
            raise ValueError('Multiple occasions for one field '+k+' '+col)
        info[col]=match
    return info


def pins():
    registry=register()
    cross=read(lat.CROSSWALK)
    bound={lat.REGISTER:cross['register_sha256'],lat.CROSSWALK:lat.CROSSWALK_HASH}
    for k in registry:
        bound[lat.directory(k)/'DOCUMENTED_METADATA.json']=cross['openesm'][k]['dictionary_sha256']
        bound.update(diary.edition(diary.previous.diary(k)))
    for mod in [lat,diary,diary.previous,lat.week8_adm2]:
        p=Path(mod.__file__)
        bound[p]=filehash(p)
    return bound


def design(unit):
    return design_for(unit,12,'LAT2 registered OpenESM diaries, same-form feeling support',
                      pins(),['LAT2-census'],peak=1.5,cap=1800)


def levels(meta,s):
    # Codebook categories and observed support are distinct, especially for sliders.
    levels=meta.get('answer_categories','')
    v=pd.to_numeric(s,errors='coerce')
    if v.count()!=s.count():return dict(categories=levels,observed_levels=s.nunique(),numeric=False)
    return dict(categories=levels,observed_levels=v.nunique(),low=v.min(),high=v.max(),numeric=True)


def support(f,cols):
    if not cols:
        return dict(complete_prompts=0,people=0,people_20=0)
    mask=f[cols].notna().all(axis=1)&f.id.notna()
    n=f.loc[mask,'id'].value_counts()
    return dict(complete_prompts=int(mask.sum()),people=len(n),people_20=int(n.ge(20).sum()))


def read_columns(k,cols):
    path=diary.previous.diary(k)
    with path.open(encoding='utf-8-sig') as fp:
        header=next(csv.reader(fp,delimiter='\t'))
    needed=['id']+sorted(set(cols)&set(header))
    if 'id' not in header or len(needed)!=len(set(needed)):
        raise ValueError('Unknown respondent key in '+k)
    return pd.read_csv(path,sep='\t',dtype={'id':str},usecols=needed,low_memory=False)


def eligible(n,people):
    return n>=6 and people>=100


def fixture():
    x=pd.DataFrame({'id':[1]*20+[2]*20,'x':[2]*40,'y':[3]*39+[None]})
    assert support(x,['x','y'])==dict(people=2,people_20=1,complete_prompts=39)
    assert eligible(6,100) and not eligible(5,100) and not eligible(6,99)
    assert len(FORMS)==35 and not set(FORMS['0057'][0].split())&set(FORMS['0057'][1].split())
    return dict(missing_excluded=True,never_pool_forms=True,people_and_item_boundary=True)


def run(unit,d,mode):
    rows=[]
    for k,keys in register().items():
        meta=documents(k,keys)
        wanted=[v for group in FORMS[k] for v in group.split()]
        if set(wanted)-set(meta):
            raise ValueError('Missing dictionary key '+k+' '+repr(set(wanted)-set(meta)))
        f=read_columns(k,wanted)
        for index,group in enumerate(FORMS[k],1):
            requested=group.split()
            cols=[c for c in requested if c in f]
            occasions={meta[c]['assessment_type'] for c in cols}
            if len(occasions)>1:raise ValueError('Different occasions in '+k)
            pleasure,activation=AXES.get(k,('',''))
            a=support(f,cols)
            rows.append(dict(diary=k,form=index,occasion=next(iter(occasions),'none'),count=len(cols),
                             items={c:levels(meta[c],f[c]) for c in cols},
                             absent=[c for c in requested if c not in f],
                             pleasure=[c for c in cols if c in pleasure.split()],
                             activation=[c for c in cols if c in activation.split()],
                             note=COMMENT.get(k,''),enters=eligible(len(cols),a['people_20']),**a))
    entrants=sorted(set(r['diary'] for r in rows if r['enters']))
    complete(d,unit,dict(diaries=len(FORMS),forms=rows,entrants=entrants))
