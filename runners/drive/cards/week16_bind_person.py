"""Week 16 PERSON source qualification. Never compare outcomes in this stage.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from . import week16_support as s
from .week16_inventory import SOURCES, safe, locate
from .week15 import require
import numpy as np
import pandas as pd

KEYS=SOURCES['PERSON'].split()


def assemble(u,d,token,replay=False):
    return s.bundle(d,token,replay,bind)


def fixture(u):
    a=pd.DataFrame({'x':[1.,2.]})
    require(membership(a,a+2,pd.concat([a,a+2])).tolist()==[1,1,2,2],'Sample boundaries')
    try:
        membership(a+2,a,pd.concat([a,a+2]))
    except Exception:
        pass
    else:
        raise ValueError('Unnoticed cohort reversal')
    return s.fixture(u)


BFAS='extrav enthus assert agree compass polite consc indust order neurot withdraw volatil openint open intel PUR_POMP M_POMP MAS_POMP A_POMP REL_POMP R_POMP GRO_POMP AUT_POMP N_POMP P_POMP'.split()
HCP='NEOFAC_O NEOFAC_C NEOFAC_E NEOFAC_A NEOFAC_N MeanPurp_Unadj SelfEff_Unadj Friendship_Unadj EmotSupp_Unadj Loneliness_Unadj PercReject_Unadj PercHostil_Unadj PercStress_Unadj'.split()
SOCIAL='status_respected status_admired status_ignored status_criticised comfort int_excluded int_angry int_proud int_success int_enthusiastic int_relaxed int_anxious int_sad int_insecure int_ashamed'.split()
TASK='intellectual overwhelmed concentrated done pleasant motivated occup_success occup_enthusiastic occup_angry occup_sad occup_anxious occup_insecure'.split()


def files():
    return [s.raw(KEYS[0],'*'+suffix+'.csv') for suffix in ['Sample1','Sample2','CombinedPOMP']]+[
        s.raw(KEYS[1],'*.csv'),s.raw(KEYS[2],'*static.tsv'),s.raw(KEYS[2],'*ts.tsv'),
        s.raw(KEYS[3],'*ts.tsv'),s.raw(KEYS[4],'assets/participants.csv')]


def inputs(u):
    return s.pinned(KEYS,files())


def membership(first,second,joint):
    x=pd.concat([first,second],ignore_index=True)[joint.columns]
    require(x.shape==joint.shape and np.allclose(x,joint,rtol=0,atol=1e-5,equal_nan=True),
            'Unresolved source membership')
    return np.repeat([1,2],[len(first),len(second)])


def bind():
    a,b,c,hcp,static,ts,bayer,person=files()
    source=[pd.read_csv(f,encoding='utf-8-sig',encoding_errors='replace',usecols=BFAS) for f in [a,b,c]]
    samples=membership(*source)
    fr=source[2]
    fr['cluster']=np.arange(len(fr))
    rows=s.table('BFAS',fr,'cluster',BFAS)
    for key in (1,2):
        rows.append(s.count('BFAS.sample'+str(key),fr.cluster,samples==key))
        rows.append(s.count('BFAS.complete'+str(key),fr.cluster,(samples==key)&fr[BFAS].notna().all(axis=1)))
    data=pd.read_csv(hcp,usecols=['Subject']+HCP)
    require(data.Subject.is_unique and data.Subject.notna().all(),'HCP key')
    rows+=s.table('HCP',data,'Subject',HCP)
    rows.append(s.count('HCP.complete',data.Subject,data[HCP].notna().all(axis=1)))
    bfi=['bfi2s_'+str(i) for i in range(1,31)]
    z=pd.read_csv(static,sep='\t',usecols=['id']+bfi)
    require(z.id.is_unique,'Nonunique inventory')
    rows+=s.table('0057',z,'id',bfi)
    t=pd.read_csv(ts,sep='\t',usecols=['id','interaction']+SOCIAL+TASK)
    rows+=s.table('0057',t,'id',['interaction']+SOCIAL+TASK)
    trait=t.id.isin(z.loc[z[bfi].notna().all(axis=1),'id'])
    for key,fields in [('social',SOCIAL),('task',TASK)]:
        rows.append(s.count('0057.'+key+'_complete',t.id,trait&t[fields].notna().all(axis=1)))
    cols=['interaction_meaningful','interaction_pleasant','interaction_type','stressed']
    rows+=s.table('0076',pd.read_csv(bayer,sep='\t',usecols=['id']+cols),'id',cols)
    pers=pd.read_csv(person,dtype=str)
    pers['key']=pers['vendor_id']+'|'+pers['participant_id']
    rows+=s.table('Seamless',pers,'key',[x for x in pers if x.endswith('_raw')])
    return dict(rows=rows,sample=len(fr),limit='The two samples match the combined table on the registered columns. Diary 0057 lacks a direct Meaning measure.')
