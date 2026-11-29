"""Count complete, fixed public field lists. Only jointly releasable counts leave."""
import re
import numpy as np
from independent_release import Entry
from runners.drive.sealed.r48_forms import choose
from runners.drive.sealed import week8_sld5 as loss
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables


def disclosed(frames, config):
    obs, known, comparators, late = loss.membership(frames, config['known'])
    groups = [*known.values(), *(frozenset(f.index) for f in frames)]
    published = {1:known[1,1], 2:known[2,1], 3:known[3,1], 4:late}
    for key,n in config['loss_counts'].items():
        roster=published[int(key)]
        if len(roster)!=n:
            raise SealedFailure(14,'Historical membership could not be verified')
        ages=set(obs.loc[list(roster),'age']//10)
        matched=frozenset(p for p in comparators if obs.at[p,'age']//10 in ages)
        groups.extend([roster,comparators,matched])
    return groups


def release(rosters,universe,known):
    cross=frozenset.intersection(*rosters)
    def count(code, people):
        return Entry({'wave':code,'n':len(people)},people)
    fine=[count(i+1,s) for i,s in enumerate(rosters)]+[count(4,cross)]
    # Exact finite-roster census. Both endpoints equal the known count.
    n=len(cross)
    summary=Entry({'wave':4,'n':n,'estimate':n,'lower':n,'upper':n},cross)
    forms={'fine':[(1,'rosters',fine)],'coarse':[(1,'rosters',[fine[1],fine[-1]])],
           'summary':[(1,'rosters',[summary])]}
    return choose(forms,universe,known)


def run(root,out,config):
    import pyreadstat
    def once():
        # The existing reader verifies full source hashes and the historical key.
        frames=loss.load(root,config['files'])
        known=disclosed(frames,config)
        rosters=[]
        for i,(name,_,_) in enumerate(config['files'],1):
            groups=config['fields'][str(i)]
            columns=[field for group in groups for field in group]
            columns=list(dict.fromkeys(['M2ID','M2FAMNUM',*columns]))
            path=root/name
            _,metadata=pyreadstat.read_sav(str(path),metadataonly=True)
            for line,group in enumerate(groups,1):
                if set(group)-set(metadata.column_names):
                    # Schema only. Line numbers refer to the eight fixed public bindings.
                    raise SealedFailure(30+line,'Public field list does not bind')
            data,meta=pyreadstat.read_sav(str(path),usecols=columns,user_missing=False)
            complete=np.ones(len(data),dtype=bool)
            for k in columns:
                values=data[k]
                excluded=[code for code,label in meta.variable_value_labels.get(k,{}).items()
                          if re.search(r'not (?:calculated|ascertained|applicable)|refus|missing|inapplic|no saq|does not have|don.t know|not interviewed',str(label),re.I)]
                complete &= (np.isfinite(values)&~values.isin(excluded)).to_numpy()
            if data.M2ID.isna().any() or data.M2ID.duplicated().any() or set(data.M2ID)!=set(frames[i-1].index):
                raise SealedFailure(14,'Roster key did not reproduce')
            complete &= data.M2FAMNUM.gt(0).to_numpy()
            rosters.append(frozenset(data.loc[complete,'M2ID']))
        universe=frozenset().union(*(frozenset(f.index) for f in frames))
        return release(rosters,universe,known)
    result=once()
    if once()!=result:
        raise SealedFailure(14,'Independent source replay differs')
    write_tables(out,result)
