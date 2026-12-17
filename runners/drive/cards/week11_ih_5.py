"""AQ5. Select social-action candidates from dictionary text before using response presence."""
import re
import pandas as pd
from . import week11_ih_diary as di,week11_ih_12 as census
from .week11_ih import design_for,complete,check

# Stems include common inflections and argument/arguing. Require a word start:
# 'physically' and 'critical' must not become calls. Separate genuine social
# actions from unverified candidates and preserve the lexical audit trail.
TERMS='want avoid urge withdraw alone company seek help talk call confront argu quarrel conflict'.split()
PATTERN=re.compile(r'(?<![a-z])('+'|'.join(TERMS)+r')',re.I)
FOCUS={
 '0076':{'preference and current state':'want_other_people pa energy fidgety',
         'last interaction':'interaction_type interaction_when interaction_number interaction_pleasant interaction_playful interaction_meaningful interaction_frequency'},
 '0063':{'current company':'social_company appreciated part_of_company misunderstood',
         'choice and obligation':'chose_doing feels_like_obligation goal_pursuit good_at_this doubt'},
 '0060':{'reported behaviour':'talkative starts_arguments helpful',
         'family and friend indicators':'argument_family argument_friend interacted_family interacted_friend'}}
SOCIAL={
 '0001':'alone social_offline social_online','0003':'argument_stress let_pass_stress socialfunc_interactions',
 '0004':'social_number','0014':'soc_who soc_who02 soc_who03','0022':'whom n_people',
 '0028':'avoid','0033':'avoid_people reassure','0035':'conflict','0040':'social_level covid_support_others',
 '0049':'helping_binary helping_effort','0050':'helping_binary helping_effort',
 '0051':'concentrated_activity_alone','0055':'family_conflict family_fight_daily family_support_daily',
 '0056':'interaction','0057':'beh_help interaction',
 '0060':'talkative starts_arguments helpful argument_family argument_friend interacted_family interacted_friend',
 '0061':'interaction_type','0062':'number_of_company no_company disagreements_conflicts contact_with_people time_with_friends',
 '0063':'appreciated part_of_company misunderstood social_company','0064':'alone',
 '0066':'digital_communication family_friends','0070':'company',
 '0072':'parenting_talked_worries stressor_argument disagreements_conflicts corona_talk_friends_family contact_with_people activity_communicating_friends',
 '0073':'seek_contact_affect impulse_contact_emotion_regulation','0076':'want_other_people interaction_type'}


def design(unit):
    return design_for(unit,5,'Wave 1 interaction forms and LAT2 dictionary search',census.pins()|di.pins(True),
                      ['LAT2-census'],cap=1800,peak=1.6,modules=[di,census])


def terms(f):
    text=' '.join(str(f.get(key) or '') for key in ['name','description','details','coding','labels'])
    return sorted({m.group(1).lower() for m in PATTERN.finditer(text)})


def wording(f):
    text=f.get('details') or f.get('description') or ''
    return ' '.join(str(text).split())


def channels(k,meta):
    target=set(SOCIAL.get(k,'').split())
    return {c:dict(terms=terms(f),reviewed_social=c in target) for c,f in meta.items()
            if terms(f) or c in target}


def fixture():
    assert terms({'name':'want_other_people','details':'help others'})==['help','want']
    assert terms({'name':'argument_friend','details':'withdraw from company'})==['argu','company','withdraw']
    assert not terms({'description':'physically critical'})
    assert len(di.FIVE+di.TWELVE)==17
    f=pd.DataFrame({'id':[1,1,1],'b':[1,2,None]})
    assert di.marginal(f,'b',range(1,7))['levels'][0]['share']==.5
    return dict(dictionary_only=True,substring_traps=True,missing_denominator=True,fields=17)


def run(unit,d,mode):
    registry=census.register()
    x=di.prev.get('0056',['id','interaction',*di.FIVE,*di.TWELVE])
    x=x.loc[x.interaction.eq(1)]
    cols=di.FIVE+di.TWELVE
    z=x.dropna(subset=cols)
    initial=dict(all_interactions=di.volume(x,'reports'),complete=di.volume(z,'reports'),
                 people_10=int(z.groupby('id').size().ge(10).sum()),
                 levels={k:di.marginal(x,k,range(1,7)) for k in cols})
    detail={}
    matches=[]
    for k,keys in registry.items():
        meta=census.documents(k,keys)
        chosen=channels(k,meta)
        # Only declared response items for focal inventories. Omit routing,
        # timing, technical metadata and open text.
        focal=[c for c in meta if c not in {'beep','group','progress','mobile_data_speed_open',
               'public_wifi_speed_open','start_time','end_time','response_duration','survey_error',
               'weekday','counter','missing_beep','hour','minute','start_date','first_beep','hour_block',
               'mobility_survey'}] if k in FOCUS else []
        requested=sorted(set(chosen)|set(focal))
        if not requested:continue
        f=census.read_columns(k,requested)
        def item(c):
            field=meta[c]
            row=dict(occasion=field['assessment_type'],held=c in f)
            if c in f:row.update(census.support(f,[c]))
            return row
        for c,sel in chosen.items():
            matches.append(dict(diary=k,field=c,**sel,**item(c)))
        if k not in FOCUS:continue
        groups={label:line.split() for label,line in FOCUS[k].items()}
        groups['all focal fields']=sorted({c for line in groups.values() for c in line})
        for when in sorted({meta[c]['assessment_type'] for c in focal}):
            groups['all substantive '+when]=[c for c in focal if meta[c]['assessment_type']==when]
        info={}
        for c in focal:
            info[c]=dict(**item(c),wording=wording(meta[c]),
                         scale=census.levels(meta[c],f[c]) if c in f else None)
        blocks={}
        for name,fields in groups.items():
            absent=[c for c in fields if c not in f]
            blocks[name]=dict(fields=fields,absent=absent,**(census.support(f,fields) if not absent else {}))
        detail[k]=dict(items=info,blocks=blocks)
    complete(d,unit,dict(interactions=initial,focused=detail,fields_searched=sum(map(len,registry.values())),
                         matches=matches,diaries_searched=len(registry)))
